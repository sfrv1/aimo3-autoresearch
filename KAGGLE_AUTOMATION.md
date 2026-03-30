# Kaggle Notebook Automation

This repo includes `scripts/run_kaggle_notebook.py`, which wraps Kaggle's official CLI to:

- pull the existing notebook metadata from Kaggle
- replace the notebook source with the local `aimo-3-autoresearch.ipynb`
- push the notebook back to Kaggle and trigger a run
- wait for the run to finish
- download the latest outputs
- copy downloaded artifacts into a timestamped folder under `results/`

## Setup

1. Install the official Kaggle CLI.
2. Authenticate it with your Kaggle API token.
3. Copy `kaggle_runner.example.json` to a local config file and set `kernel_ref`.

## Usage

```bash
python3 scripts/run_kaggle_notebook.py --config kaggle_runner.json
```

You can also pass values directly:

```bash
python3 scripts/run_kaggle_notebook.py \
  --kernel-ref vsafronov/your-notebook-slug \
  --notebook aimo-3-autoresearch.ipynb \
  --results-dir results \
  --accelerator NvidiaH100
```

## Output Layout

Each successful run creates a folder like:

```text
results/
  your-notebook-slug_YYYYMMDD_HHMMSS/
    traces/
    results/
    output/
    run_manifest.json
```

If Kaggle returns files that already include `traces/` or `results/` in their paths, those are preserved. If a file does not match either bucket, it is stored under `output/`.
