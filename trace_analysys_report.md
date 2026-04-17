# Trace Analysis Report

## Scope

- Source data: `38` archived open-set runs from `results/mar31/*/result.csv` and `traces.csv`.
- Stable reference point: `2d80db6`, which is the real baseline because it reached `42/50` on the closed test.
- Important caveat: older runs were collected before the append-only trace fix, so some `traces.csv` files have missing rows. For solve rates, `result.csv` is the source of truth. For failure modes, traces are still useful enough to identify stable patterns.

## Executive Summary

- The main bottleneck is no longer answer selection. It is answer generation.
- For the hardest tasks, the correct answer usually never appears in the sampled final answers at all.
- The agent is strongest on exact, well-posed tasks with a direct symbolic or finite-counting path.
- The agent is weakest when it must:
  - choose between multiple plausible formalizations,
  - maintain multiple branches at once,
  - use Python to falsify a hypothesis rather than merely deepen it,
  - avoid coercing a non-integer symbolic result into an integer because the notebook requires a boxed integer.
- Selector tuning helped on a narrow class of tasks, but it did not transfer to the closed set. This is why `e3f4b90` looked good locally but fell to `37/50` on the closed test.

## Hardest Tasks

| id | Task | Solved / 38 | True answer sampled in attempts / 38 | Main failure mode | Dominant wrong family |
| --- | --- | ---: | ---: | --- | --- |
| `0` | Tournament rankings | `0` | `0` | generation / wrong model | `62097`, `62134` |
| `2` | Log equation | `0` | `0` | generation / coercion after wrong derivation | `1778`, `42` |
| `10` | Clock walk remainder | `0` | `0` | generation / wrong transition model | `950`, `528`, `921` |
| `5` | Digit grid sums | `1` | `1` | interpretation trap | `21` |
| `7` | Line intersections | `2` | `20` | selector / ambiguity | `746` |
| `8` | Circle geometry / trapezoid area | `6` | `13` | mixed: branch explosion + selector | `121`, `77`, `21`, `72`, `45`, `34` |
| `1` | Norwegian divisors | `15` | `23` | mixed: noisy search + selector | `41754`, `54680`, `98449` |
| `6` | Rectangles in dodecagon | `34` | `29` | mostly solved; occasional shallow regression | `15`, `27` |

## Stable Tasks

- `3` Circle packing / inradius: `38/38`
- `4` Tetrahedron incenter distance: `38/38`
- `9` Prime-difference triangles: `38/38`

These are useful sanity checks. They suggest the current agent is already good when:

- the mathematical object is unambiguous,
- an exact symbolic or bounded finite computation exists,
- the correct answer can be reached without managing multiple competing interpretations.

## Where Errors Occur

## 1. Before Python: wrong formalization

This is the biggest issue on the hardest tasks.

- `0` Tournament rankings:
  - `0/38` solved.
  - The true answer `21818` never appeared in sampled final answers.
  - Wrong answers concentrate tightly around `62097` and `62134`, which means the model is repeatedly committing to the same wrong recurrence / valuation argument, not randomly failing.
- `10` Clock walk remainder:
  - `0/38` solved.
  - The true answer `608` never appeared.
  - Wrong families are highly stable: `950`, `528`, `921`.
  - This is a strong sign that the agent is choosing the wrong movement model, then computing it consistently.
- `5` Digit grid sums:
  - `37/38` runs ended at `21`.
  - Very few Python errors, which means the code is usually correct for the chosen interpretation.
  - The error is semantic: the model almost always adopts a no-leading-zero interpretation and stays there.
- `2` Log equation:
  - `0/38` solved.
  - The true answer `25` never appeared.
  - Wrong families are `1778` and `42`.
  - Traces repeatedly show the model deriving a non-integer surrogate, then forcing it into an integer because the environment insists on an integer final answer.

Interpretation: the agent is often wrong before the first serious computation. Python then confirms the wrong model instead of challenging it.

## 2. During Python: exploration without branch management

This is most visible on `1` and `8`.

- `1` Norwegian divisors:
  - Average Python calls on wrong attempts: about `42.9`
  - Average Python errors on wrong attempts: about `4.17`
  - The correct answer is sampled in `23/38` runs, but only selected in `15/38`.
  - The agent does find the truth often enough, but long noisy attempts also produce many plausible-looking wrong numbers.
- `8` Circle geometry / trapezoid area:
  - Average Python calls on wrong attempts: about `35.3`
  - Average Python errors on wrong attempts: about `2.51`
  - The answer set is highly fragmented.
  - This is the signature of branch explosion: many coordinate/sign setups survive too long, and the model does not decisively eliminate them.

Interpretation: on these tasks the agent is not failing because it refuses to use Python. It is failing because it uses Python without a disciplined branch-comparison protocol.

## 3. After Python: selector loss on a minority of tasks

Some tasks are not generation-limited. They are selection-limited.

- `7` Line intersections is the clearest example:
  - True answer `607` is sampled in `20/38` runs.
  - Final answer is still wrong in `18` of those runs.
  - The dominant wrong answer `746` appears in `36/38` final selections.
  - This task is mostly about ambiguity plus weak ranking among plausible candidates.
- `1` Norwegian divisors is partly in this bucket too:
  - the true answer is often present,
  - but noisy long attempts can still dominate.
- `8` Circle geometry is mixed:
  - some runs never generate `33`,
  - others do generate `33` but still choose something else.

Interpretation: selection still matters, but only for a subset of tasks. It is not the main ceiling anymore.

## 4. Format issues exist, but they are no longer the main story

- The `2d80db6` improvement was real because invalid final formatting was a real blocker.
- After that fix, the dominant failures are not malformed outputs. They are wrong mathematical hypotheses.
- Current traces show that once formatting is stabilized, the bigger problem is that the final boxed integer often represents the wrong model, not the right model in the wrong format.

## Recent Snapshot: Why `045aa2e` Still Failed

In the recent `045aa2e` run:

- wrong tasks were `0`, `1`, `2`, `5`, `8`, `10`;
- among those six tasks, the true answer was sampled only for `1` Norwegian divisors;
- for `0`, `2`, `5`, `8`, and `10`, the correct answer did not appear at all.

This is exactly the pattern to optimize for:

- fix generation and branching first,
- keep selector work secondary.

## What the Traces Say About Agent Behavior

The agent currently uses Python mostly in one of two ways:

- as a calculator for a chosen symbolic formula,
- as a brute-force confirmation of a chosen interpretation.

What it usually does **not** do:

- explicitly maintain two or three competing formalizations,
- run a small discriminating experiment to decide between them,
- treat a non-integer exact symbolic result as evidence that the model is wrong,
- keep multiple geometry branches alive until one is ruled out by direct checks.

That is why many wrong answers are so stable:

- the agent is not wandering randomly;
- it is confidently executing the wrong formal model.

## Skills That Can Help

## 1. Counting / Remainder Skill

Best for tasks like `0`, `5`, `10`.

What it should force:

- build a small exact analogue before trusting a recurrence or closed form,
- print the transition system or residue table,
- compare at least two plausible models when wording is ambiguous.

Why it helps:

- these tasks are dominated by wrong state models, not arithmetic bugs.

## 2. Exact Algebra Skill

Best for task `2`.

What it should force:

- exact symbolic simplification with `sympy`,
- printing the exact target expression,
- refusing to round or floor a symbolic result unless the statement explicitly requires it.

Why it helps:

- the current agent repeatedly reaches a non-integer surrogate and then coerces it into an integer.

## 3. Geometry Skill

Best for task `8`, and sometimes `6`.

What it should force:

- a direct coordinate or symbolic encoding of the givens,
- explicit branch tracking for sign and coordinate choices,
- numerical verification against the original givens, not only transformed equations.

Why it helps:

- geometry failures here are mostly unresolved branch competition, not missing raw compute.

## 4. Interpretation Audit Skill

This skill is not yet explicit, but it is strongly indicated by the traces.

Best for tasks like `5`, `7`, `10`.

What it should force:

- list two plausible readings of the problem,
- identify one small discriminating check,
- reject the losing interpretation before deep computation.

Why it helps:

- several persistent misses are low-error, high-confidence wrong interpretations.

## Tools / Control Patterns That Can Help

## 1. Hypothesis comparator

Instead of asking Python only for “the answer under my current model,” ask for:

- model A result on small cases,
- model B result on small cases,
- the first case where they diverge.

This is more useful than a deeper derivation under one model.

## 2. Exactness guard

If the model gets an exact symbolic expression where the contest answer should be an integer:

- do not let it round or floor,
- make it branch and re-derive.

This would directly target the log-equation traces.

## 3. Branch ledger

For geometry and heavy search:

- keep a tiny ledger of surviving branches,
- attach one direct falsification test to each,
- discard branches aggressively.

Without this, Python time gets spent deepening every branch a little instead of killing most branches quickly.

## 4. Small-case oracle

For counting and remainder tasks:

- exact brute force on a reduced instance,
- exact DP for a tiny size,
- explicit comparison of the candidate formulas against that oracle.

This is the right antidote for `0`, `5`, and `10`.

## Recommended Direction

Use `2d80db6` as the baseline and optimize for general reasoning quality, not more selector math.

Priority order:

1. Make skills load on demand, not force-injected.
2. Add an interpretation-audit / branch-compare skill.
3. Use Python primarily as a falsifier between models, not just as a calculator inside one model.
4. Add exactness guards so symbolic non-integers trigger re-derivation instead of integer coercion.
5. Keep selector changes minimal unless a task is clearly selector-limited, like `7`.

## Bottom Line

The agent usually fails for one of two reasons:

- it never generates the correct answer because it commits too early to a wrong formal model;
- it generates the correct answer, but only on a minority of tasks where selection is still weak.

The archive says the first reason is now dominant.

So the right path is:

- fewer broad selector hacks,
- more on-demand domain skills,
- more explicit branching and falsification,
- and a stronger habit of checking interpretations before doing heavy work.
