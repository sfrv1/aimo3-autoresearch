# aimo-3-autoresearch

This repository tracks an iterative research loop for a Kaggle notebook submitted to the AI Mathematical Olympiad Progress Prize 3 competition. The main artifact is [aimo-3-autoresearch.ipynb](aimo-3-autoresearch.ipynb): an LLM-based math-solving agent that uses reasoning plus Python tool calls to solve olympiad-style problems under Kaggle notebook constraints.

## What is AIMO3?

AIMO3 is the third AI Mathematical Olympiad Progress Prize on Kaggle. The task is to build an open notebook system that solves original olympiad-style math problems spanning algebra, combinatorics, geometry, and number theory.

## What is autoresearch?

In this repository, "autoresearch" means an experiment loop:

1. Change the solver notebook.
2. Push it to Kaggle and run an evaluation.
3. Download `result.csv` and `traces.csv`.
4. Archive the run under `results/`.
5. Keep or discard the idea based on measured performance.
6. Record the result in `results.tsv` and the qualitative lesson in `JOURNAL.md`.

The goal is not just to improve the public open-set score, but to find changes that transfer to the hidden closed evaluation as well.

## Final Results

The repository currently contains `53` logged experiments and `2` kept improvements.

The best confirmed transfer baseline is commit `2d80db6`:

| Metric | Result |
| --- | --- |
| Initial archived run | `4/11` open-set tasks solved |
| Best stable archived run | `mar31/2d80db6` |
| Open-set score | `6/11` |
| Hidden closed-test score | `42/50` |
| Runtime | `3133.9s` |
| Peak memory | `74.0 GB` |

Later experiments occasionally tied the `6/11` open-set score, but none beat the `42/50` hidden-test result. Some improvements that looked promising locally turned out to be open-set overfitting.

Solved tasks in the stable `2d80db6` run:

- Norwegian divisors
- Tetrahedron incenter distance
- Rectangles in a dodecagon
- Circles in a triangle
- Prime-difference triangles on a 20-gon
- Circle-intersection trapezoid area

## Plots

### Experiment Progress

This plot is generated from [results.tsv](results.tsv) and shows every experiment, the kept improvements, and the running best score.

![Autoresearch progress](charts/autoresearch-chart.svg)

### Hypothesis Groups

This plot groups the experiment ideas from [JOURNAL.md](JOURNAL.md) into major themes and marks which directions were successful, neutral, or unsuccessful.

![Hypothesis groups](charts/journal_hypothesis_groups.svg)

## Repository Layout

- [aimo-3-autoresearch.ipynb](aimo-3-autoresearch.ipynb): Kaggle notebook that contains the solver.
- [results.tsv](results.tsv): experiment ledger with score, runtime, memory, status, and short description.
- [JOURNAL.md](JOURNAL.md): qualitative notes for each experiment.
- [results/](results): archived `result.csv` and `traces.csv` files for completed runs.
- [outputs/](outputs): latest downloaded Kaggle outputs.
- [result_summary.py](result_summary.py): prints a compact summary for one archived run.
- [plot_results.py](plot_results.py): regenerates the progress chart.
- [plot_hypothesis_groups.py](plot_hypothesis_groups.py): regenerates the hypothesis-group plot and summary.
- [trace_analysys_report.md](trace_analysys_report.md): failure-mode analysis across archived traces.

## Common Commands

Push the notebook to Kaggle:

```bash
kaggle kernels push
```

Download the latest outputs:

```bash
kaggle kernels output vsafronov/aimo-3-autoresearch -p ./outputs
```

Summarize an archived run:

```bash
python3 result_summary.py mar31/2d80db6
```

Regenerate the plots:

```bash
python3 plot_results.py
python3 plot_hypothesis_groups.py
```
