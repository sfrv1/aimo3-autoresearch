---
name: autoresearch
description: This is a skill that allows you to research solutions to aimo3 contest on kaggle. Run one iteration of autoresearch loop - sutudy how to improve mathematical problems solving skill of an agent, implement it, benchmark it, and commit.
---

# Setup
To set up a new experiment, work with the user to:

- Agree on a run tag: propose a tag based on today's date (e.g. mar5). The branch autoresearch/<tag> must not already exist — this is a fresh run.

- Create the branch: git checkout -b autoresearch/<tag> from current master.
- Read the in-scope files: The repo is small. Read these files for full context:
    - prepare.py — fixed constants, data prep, tokenizer, dataloader, evaluation. Do not modify.
    - aimo-3-autoresearch.ipynb — the file you modify. LLM agent solver that solves mathematical puzzles.

Verify data exists: Check that ~/.cache/autoresearch/ contains data shards and a tokenizer. If not, tell the human to run uv run prepare.py.
Initialize results.tsv: Create results.tsv with just the header row. The baseline will be recorded after the first run.
Confirm and go: Confirm setup looks good.
Once you get confirmation, kick off the experimentation.
