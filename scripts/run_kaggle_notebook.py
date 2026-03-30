#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SUCCESS_PATTERNS = (
    r"\bcomplete\b",
    r"\bcompleted\b",
    r"\bsuccess\b",
    r"\bsucceeded\b",
    r"\bfinished\b",
)
FAILURE_PATTERNS = (
    r"\berror\b",
    r"\bfailed\b",
    r"\bfailure\b",
    r"\bcancelled\b",
    r"\bcanceled\b",
    r"\bkilled\b",
    r"\binvalid\b",
)
RUNNING_PATTERNS = (
    r"\brunning\b",
    r"\bqueued\b",
    r"\bpending\b",
    r"\bstarting\b",
    r"\bpreparing\b",
)


class KaggleAutomationError(RuntimeError):
    pass


@dataclass
class RunnerConfig:
    kernel_ref: str
    notebook_path: Path
    results_dir: Path
    accelerator: str | None
    poll_interval_seconds: int
    run_timeout_seconds: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Push a notebook to Kaggle with the official CLI, wait for the run, "
            "download the latest outputs, and store artifacts under results/."
        )
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="Path to a JSON config file. CLI flags override config values.",
    )
    parser.add_argument(
        "--kernel-ref",
        help="Kaggle notebook reference in owner/slug format.",
    )
    parser.add_argument(
        "--notebook",
        type=Path,
        help="Notebook to upload.",
    )
    parser.add_argument(
        "--results-dir",
        type=Path,
        help="Local folder where downloaded outputs will be stored.",
    )
    parser.add_argument(
        "--accelerator",
        help="Optional accelerator override for `kaggle kernels push --accelerator`.",
    )
    parser.add_argument(
        "--poll-interval",
        type=int,
        default=None,
        help="Seconds between `kaggle kernels status` checks.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=None,
        help="Maximum number of seconds to wait for the Kaggle run to finish.",
    )
    parser.add_argument(
        "--keep-staging-dir",
        action="store_true",
        help="Keep the generated temporary Kaggle staging directory for debugging.",
    )
    return parser.parse_args()


def load_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise KaggleAutomationError(f"Config file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise KaggleAutomationError(f"Invalid JSON in config file: {path}") from exc


def build_config(args: argparse.Namespace) -> RunnerConfig:
    raw: dict[str, Any] = {}
    if args.config:
        raw.update(load_json(args.config))

    kernel_ref = args.kernel_ref or raw.get("kernel_ref")
    notebook_path = args.notebook or raw.get("notebook_path") or "aimo-3-autoresearch.ipynb"
    results_dir = args.results_dir or raw.get("results_dir") or "results"
    accelerator = args.accelerator if args.accelerator is not None else raw.get("accelerator")
    poll_interval = (
        args.poll_interval
        if args.poll_interval is not None
        else raw.get("poll_interval_seconds", 30)
    )
    timeout = args.timeout if args.timeout is not None else raw.get("run_timeout_seconds", 6 * 60 * 60)

    if not kernel_ref:
        raise KaggleAutomationError(
            "Missing kernel reference. Pass --kernel-ref owner/slug or set kernel_ref in the config."
        )

    notebook_path = Path(notebook_path).expanduser().resolve()
    results_dir = Path(results_dir).expanduser().resolve()

    if not notebook_path.exists():
        raise KaggleAutomationError(f"Notebook not found: {notebook_path}")

    if notebook_path.suffix != ".ipynb":
        raise KaggleAutomationError(
            f"Expected a notebook file ending in .ipynb, got: {notebook_path.name}"
        )

    return RunnerConfig(
        kernel_ref=kernel_ref,
        notebook_path=notebook_path,
        results_dir=results_dir,
        accelerator=accelerator,
        poll_interval_seconds=int(poll_interval),
        run_timeout_seconds=int(timeout),
    )


def run_command(
    cmd: list[str],
    *,
    cwd: Path | None = None,
    quiet: bool = False,
) -> subprocess.CompletedProcess[str]:
    if not quiet:
        print(f"$ {shlex.join(cmd)}")

    try:
        result = subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            check=False,
            text=True,
            capture_output=True,
        )
    except FileNotFoundError as exc:
        raise KaggleAutomationError(
            f"Command not found: {cmd[0]}. Install Kaggle CLI and ensure `kaggle` is on PATH."
        ) from exc

    if not quiet:
        if result.stdout.strip():
            print(result.stdout.strip())
        if result.stderr.strip():
            print(result.stderr.strip(), file=sys.stderr)

    if result.returncode != 0:
        raise KaggleAutomationError(
            f"Command failed with exit code {result.returncode}: {shlex.join(cmd)}\n"
            f"stdout:\n{result.stdout}\n"
            f"stderr:\n{result.stderr}"
        )
    return result


def ensure_kaggle_cli() -> None:
    if shutil.which("kaggle") is None:
        raise KaggleAutomationError(
            "The `kaggle` CLI was not found on PATH. Install it first, then authenticate with your Kaggle API token."
        )


def stage_kernel_bundle(config: RunnerConfig, staging_dir: Path) -> Path:
    metadata_path = staging_dir / "kernel-metadata.json"
    notebook_target = staging_dir / config.notebook_path.name

    print(f"Preparing staging bundle in {staging_dir}")
    run_command(
        [
            "kaggle",
            "kernels",
            "pull",
            "-m",
            "-p",
            str(staging_dir),
            config.kernel_ref,
        ]
    )

    metadata = load_json(metadata_path)
    metadata["code_file"] = notebook_target.name
    metadata["id"] = config.kernel_ref
    metadata.setdefault("kernel_type", "notebook")
    metadata.setdefault("language", "python")
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    shutil.copy2(config.notebook_path, notebook_target)
    return metadata_path


def parse_status_output(raw_status: str) -> str:
    text = raw_status.strip().lower()
    for pattern in FAILURE_PATTERNS:
        if re.search(pattern, text):
            return "failed"
    for pattern in SUCCESS_PATTERNS:
        if re.search(pattern, text):
            return "complete"
    for pattern in RUNNING_PATTERNS:
        if re.search(pattern, text):
            return "running"
    return "unknown"


def wait_for_completion(config: RunnerConfig) -> str:
    deadline = time.monotonic() + config.run_timeout_seconds
    last_status_text: str | None = None

    while True:
        result = run_command(
            ["kaggle", "kernels", "status", config.kernel_ref],
            quiet=True,
        )
        combined_output = "\n".join(
            part for part in (result.stdout.strip(), result.stderr.strip()) if part
        )
        state = parse_status_output(combined_output)

        if combined_output != last_status_text:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] Kaggle status: {combined_output or '<empty response>'}")
            last_status_text = combined_output

        if state == "complete":
            return combined_output
        if state == "failed":
            raise KaggleAutomationError(
                "Kaggle run finished in a failed state.\n"
                f"Latest status output:\n{combined_output}"
            )
        if time.monotonic() >= deadline:
            raise KaggleAutomationError(
                f"Timed out after {config.run_timeout_seconds} seconds waiting for Kaggle run "
                f"{config.kernel_ref} to complete.\nLatest status output:\n{combined_output}"
            )

        time.sleep(config.poll_interval_seconds)


def copy_file(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def classify_output(relative_path: Path) -> Path | None:
    lower_parts = [part.lower() for part in relative_path.parts]
    for marker in ("traces", "results"):
        if marker in lower_parts:
            marker_index = lower_parts.index(marker)
            return Path(*relative_path.parts[marker_index:])

    filename = relative_path.name.lower()
    if "trace" in filename:
        return Path("traces") / relative_path.name
    if "result" in filename or "submission" in filename:
        return Path("results") / relative_path.name
    return None


def collect_outputs(download_dir: Path, artifact_dir: Path) -> list[str]:
    downloaded_files = sorted(path for path in download_dir.rglob("*") if path.is_file())
    if not downloaded_files:
        raise KaggleAutomationError(
            "Kaggle reported success, but `kaggle kernels output` did not download any files."
        )

    copied: list[str] = []
    fallback_bucket = artifact_dir / "output"

    for source in downloaded_files:
        relative = source.relative_to(download_dir)
        classified = classify_output(relative)
        destination = artifact_dir / classified if classified else fallback_bucket / relative
        copy_file(source, destination)
        copied.append(str(destination.relative_to(artifact_dir)))

    return copied


def write_manifest(
    *,
    artifact_dir: Path,
    config: RunnerConfig,
    run_status_output: str,
    copied_files: list[str],
) -> None:
    manifest = {
        "kernel_ref": config.kernel_ref,
        "notebook_path": str(config.notebook_path),
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "status_output": run_status_output,
        "files": copied_files,
    }
    (artifact_dir / "run_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    args = parse_args()
    config = build_config(args)
    ensure_kaggle_cli()
    config.results_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = config.kernel_ref.split("/", 1)[1].replace("/", "-")
    artifact_dir = config.results_dir / f"{slug}_{timestamp}"

    temp_root_path = Path(tempfile.mkdtemp(prefix="kaggle-run-", dir="/tmp"))

    try:
        staging_dir = temp_root_path / "kernel"
        download_dir = temp_root_path / "download"
        staging_dir.mkdir(parents=True, exist_ok=True)
        download_dir.mkdir(parents=True, exist_ok=True)

        stage_kernel_bundle(config, staging_dir)

        push_cmd = ["kaggle", "kernels", "push", "-p", str(staging_dir)]
        if config.accelerator:
            push_cmd.extend(["--accelerator", config.accelerator])
        run_command(push_cmd)

        run_status_output = wait_for_completion(config)

        run_command(
            [
                "kaggle",
                "kernels",
                "output",
                config.kernel_ref,
                "-p",
                str(download_dir),
                "-o",
            ]
        )

        artifact_dir.mkdir(parents=True, exist_ok=False)
        copied_files = collect_outputs(download_dir, artifact_dir)
        write_manifest(
            artifact_dir=artifact_dir,
            config=config,
            run_status_output=run_status_output,
            copied_files=copied_files,
        )

        print(f"Artifacts saved to {artifact_dir}")
        return 0
    except KaggleAutomationError as exc:
        print(str(exc), file=sys.stderr)
        if args.keep_staging_dir and temp_root_path is not None:
            print(f"Temporary files were kept in {temp_root_path}", file=sys.stderr)
        return 1
    finally:
        if temp_root_path is not None and not args.keep_staging_dir:
            shutil.rmtree(temp_root_path, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
