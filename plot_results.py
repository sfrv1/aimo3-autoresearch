#!/usr/bin/env python3

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from html import escape
from pathlib import Path


RESULTS_PATH = Path("results.tsv")
OUTPUT_PATH = Path("charts/autoresearch-chart.svg")


@dataclass(frozen=True)
class RunResult:
    index: int
    commit: str
    tasks: float
    memory_gb: float
    time_seconds: float
    status: str
    description: str


def load_results(path: Path) -> list[RunResult]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        rows: list[RunResult] = []
        for index, row in enumerate(reader, start=1):
            rows.append(
                RunResult(
                    index=index,
                    commit=(row.get("commit") or "").strip(),
                    tasks=float(row.get("tasks") or 0.0),
                    memory_gb=float(row.get("memory_gb") or 0.0),
                    time_seconds=float(row.get("time") or 0.0),
                    status=(row.get("status") or "").strip().lower(),
                    description=" ".join((row.get("description") or "").split()),
                )
            )
    return rows


def clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def x_position(index: int, count: int, left: float, width: float) -> float:
    if count <= 1:
        return left + width / 2
    return left + (index - 1) * width / (count - 1)


def y_position(value: float, minimum: float, maximum: float, top: float, height: float) -> float:
    if maximum <= minimum:
        return top + height / 2
    ratio = (value - minimum) / (maximum - minimum)
    return top + height - ratio * height


def svg_line(x1: float, y1: float, x2: float, y2: float, **attrs: object) -> str:
    attr_text = " ".join(f'{key.replace("_", "-")}="{escape(str(value))}"' for key, value in attrs.items())
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" {attr_text} />'


def svg_circle(cx: float, cy: float, r: float, **attrs: object) -> str:
    attr_text = " ".join(f'{key.replace("_", "-")}="{escape(str(value))}"' for key, value in attrs.items())
    return f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" {attr_text} />'


def svg_text(x: float, y: float, text: str, **attrs: object) -> str:
    attr_text = " ".join(f'{key.replace("_", "-")}="{escape(str(value))}"' for key, value in attrs.items())
    return f'<text x="{x:.2f}" y="{y:.2f}" {attr_text}>{escape(text)}</text>'


def build_running_best_segments(points: list[tuple[float, float]]) -> list[str]:
    if not points:
        return []

    segments: list[str] = []
    for current, nxt in zip(points, points[1:]):
        x1, y1 = current
        x2, y2 = nxt
        segments.append(
            svg_line(
                x1,
                y1,
                x2,
                y1,
                stroke="#22c55e",
                stroke_width="2.2",
            )
        )
        if y1 != y2:
            segments.append(
                svg_line(
                    x2,
                    y1,
                    x2,
                    y2,
                    stroke="#22c55e",
                    stroke_width="2.2",
                )
            )
    return segments


def build_chart(results: list[RunResult]) -> str:
    width = 1440
    height = 820
    left = 86.0
    right = 42.0
    top = 72.0
    bottom = 92.0
    plot_width = width - left - right
    plot_height = height - top - bottom

    tasks = [result.tasks for result in results]
    min_task = min(tasks)
    max_task = max(tasks)
    y_min = min_task - 0.4
    y_max = max_task + 0.4
    if y_max - y_min < 1.0:
        y_min -= 0.5
        y_max += 0.5

    count = len(results)
    running_best_value = float("-inf")
    running_best_points: list[tuple[float, float]] = []
    keep_count = sum(1 for result in results if result.status == "keep")

    point_lookup: list[tuple[RunResult, float, float, bool]] = []
    for result in results:
        x = x_position(result.index, count, left, plot_width)
        y = y_position(result.tasks, y_min, y_max, top, plot_height)
        is_new_best = result.tasks > running_best_value
        if is_new_best:
            running_best_value = result.tasks
        best_y = y_position(running_best_value, y_min, y_max, top, plot_height)
        running_best_points.append((x, best_y))
        point_lookup.append((result, x, y, is_new_best))

    grid_values = sorted({int(result.tasks) for result in results})
    x_tick_step = max(1, math.ceil(count / 6))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Autoresearch progress chart</title>',
        '<desc id="desc">Progress chart generated from results.tsv, showing discarded runs, kept runs, and the running best trajectory.</desc>',
        f'<rect width="{width}" height="{height}" fill="#ffffff" />',
    ]

    for value in grid_values:
        y = y_position(float(value), y_min, y_max, top, plot_height)
        parts.append(svg_line(left, y, width - right, y, stroke="#e5e7eb", stroke_width="1"))
        parts.append(
            svg_text(
                left - 14,
                y + 4,
                str(value),
                fill="#374151",
                font_size="24",
                text_anchor="end",
                font_family="Arial, sans-serif",
            )
        )

    for tick in range(1, count + 1):
        if tick != 1 and tick != count and tick % x_tick_step != 0:
            continue
        x = x_position(tick, count, left, plot_width)
        parts.append(svg_line(x, top, x, height - bottom, stroke="#f3f4f6", stroke_width="1"))
        parts.append(
            svg_text(
                x,
                height - bottom + 24,
                str(tick),
                fill="#374151",
                font_size="24",
                text_anchor="middle",
                font_family="Arial, sans-serif",
            )
        )

    parts.append(svg_line(left, top, left, height - bottom, stroke="#111827", stroke_width="1.2"))
    parts.append(svg_line(left, height - bottom, width - right, height - bottom, stroke="#111827", stroke_width="1.2"))

    parts.extend(build_running_best_segments(running_best_points))

    for result, x, y, is_new_best in point_lookup:
        is_keep = result.status == "keep"
        fill = "#22c55e" if is_keep else "#d1d5db"
        stroke = "#15803d" if is_keep else "#9ca3af"
        radius = 10 if is_keep else 6
        parts.append(svg_circle(x, y, radius, fill=fill, stroke=stroke, stroke_width="1"))
        if is_new_best:
            parts.append(svg_circle(x, y, 7.2, fill="none", stroke="#22c55e", stroke_width="1.8"))

    for result, x, y, is_new_best in point_lookup:
        if not (result.status == "keep" or is_new_best):
            continue
        label = "baseline" if result.index == 1 else result.description
        if x > left + plot_width * 0.72:
            label_x = x - 6
            text_anchor = "end"
        else:
            label_x = x + 6
            text_anchor = "start"
        label_y = clamp(y - 10, top + 14, height - bottom - 12)
        parts.append(
            svg_text(
                label_x,
                label_y,
                label,
                fill="#16a34a",
                font_size="20",
                font_family="Arial, sans-serif",
                text_anchor=text_anchor,
                transform=f"rotate(-5 {label_x:.2f} {label_y:.2f})",
            )
        )

    parts.append(
        svg_text(
            width / 2,
            52,
            f"Autoresearch Progress: {count} Experiments, {keep_count} Kept Improvements",
            fill="#111827",
            font_size="28",
            font_family="Arial, sans-serif",
            text_anchor="middle",
        )
    )
    parts.append(
        svg_text(
            width / 2,
            height - 28,
            "Experiment #",
            fill="#111827",
            font_size="32",
            font_family="Arial, sans-serif",
            text_anchor="middle",
        )
    )
    parts.append(
        svg_text(
            22,
            height / 2,
            "Solved tasks (higher is better)",
            fill="#111827",
            font_size="32",
            font_family="Arial, sans-serif",
            text_anchor="middle",
            transform=f"rotate(-90 22 {height / 2:.2f})",
        )
    )

    legend_x = width - right - 134
    legend_y = 18
    parts.append(f'<rect x="{legend_x:.2f}" y="{legend_y:.2f}" width="128" height="70" rx="6" fill="#ffffff" stroke="#d1d5db" />')
    parts.append(svg_circle(legend_x + 16, legend_y + 18, 3.4, fill="#d1d5db", stroke="#9ca3af", stroke_width="1"))
    parts.append(svg_text(legend_x + 30, legend_y + 22, "Discarded", fill="#111827", font_size="24", font_family="Arial, sans-serif"))
    parts.append(svg_circle(legend_x + 16, legend_y + 38, 4.8, fill="#22c55e", stroke="#15803d", stroke_width="1"))
    parts.append(svg_text(legend_x + 30, legend_y + 42, "Kept", fill="#111827", font_size="24", font_family="Arial, sans-serif"))
    parts.append(svg_line(legend_x + 9, legend_y + 57, legend_x + 23, legend_y + 57, stroke="#22c55e", stroke_width="2.2"))
    parts.append(svg_text(legend_x + 30, legend_y + 61, "Running best", fill="#111827", font_size="24", font_family="Arial, sans-serif"))

    if results:
        best_result = max(results, key=lambda result: result.tasks)
        avg_minutes = sum(result.time_seconds for result in results) / len(results) / 60.0
        parts.append(
            svg_text(
                left,
                30,
                f"Best: {best_result.tasks:.0f} tasks ({best_result.commit}) | Avg runtime: {avg_minutes:.1f} min",
                fill="#6b7280",
                font_size="26",
                font_family="Arial, sans-serif",
            )
        )

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> int:
    results = load_results(RESULTS_PATH)
    if not results:
        raise SystemExit("results.tsv is empty.")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(build_chart(results), encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
