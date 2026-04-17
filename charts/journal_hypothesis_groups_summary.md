# Hypothesis Groups

## Prompt & Interpretation

Experiments that changed how the model reads the problem statement, audits assumptions, or receives wording-specific guidance.

- Total hypotheses: 7
- Outcomes: successful=1, neutral=2, unsuccessful=4
- Included experiments:
  - `initial_run`: Added explicit constraint extraction and assumption-audit steps to the system prompt.
  - `a19eb28`: Tried prompt-family diversification plus a slightly higher early-stop threshold.
  - `fa9a09f`: Used a tighter shared assumption-audit prompt for every attempt.
  - `ac1be8c`: Added a global prompt reminder about leading-zero conventions.
  - `c896e64`: Added narrow caution text for the digit-grid and line-concurrency wording traps.
  - `4ac0c5a`: Added a generation-side prompt reminder to verify formulas on a small brute-force case before extrapolating.
  - `abbab3f`: Prompted attempts that self-reported ambiguity or underdetermination to test the standard well-posed reading before finalizing.

## Selector & Aggregation

Experiments that changed how multiple attempts, tool evidence, or ambiguity signals were scored, clustered, or selected into the final answer.

- Total hypotheses: 12
- Outcomes: successful=1, neutral=1, unsuccessful=10
- Included experiments:
  - `3c53723`: Added a selector fallback that improved answer aggregation.
  - `ebacc23`: Added a clean-verified bonus and zero-Python penalty into cluster scoring.
  - `e49e8ac`: Used replay-screened fallback to replace an error-tainted winner with a steadier challenger.
  - `3aaa597`: Tried a narrower selector override for shallow or errorful winner clusters.
  - `7b627e3`: Let answer selection harvest short answer-like integers from Python output as partial tool-side evidence.
  - `1ff4d46`: Moved ambiguity detection into the selector so self-reported underdetermined winners could lose to steadier alternatives.
  - `bfc3c68`: Added a narrow selector fallback that let a fully untainted 2-vote challenger override a mixed-support winner.
  - `7166f0c`: Tightened the inherited zero-Python override so a challenger had to match or beat the winner on average confidence per vote.
  - `0763117`: Replaced the hard zero-Python override with a smooth zero-Python penalty inside answer ranking.
  - `b1d46ff`: Filtered the selector so attempts with more than 9 Python errors could not vote unless no candidates remained.
  - `e3f4b90`: Kept the noisy-attempt filter, removed the late zero-Python fallback, and folded a direct zero-Python penalty into the main selector score.
  - `045aa2e`: Added a guarded singleton-cluster fallback that could switch from an errorful winner to a much shorter Python-backed alternative.

## Search Budget & Scheduling

Experiments that changed the search budget or attempt orchestration, such as early-stop policy, temperature diversity, challenger waves, timeout budget, or attempt count.

- Total hypotheses: 6
- Outcomes: successful=0, neutral=1, unsuccessful=5
- Included experiments:
  - `d0ecef1`: Made early stop stricter by requiring verified consensus.
  - `f69b4ac`: Cycled temperatures across attempts to increase decoding diversity.
  - `001cbfe`: Split the schedule into standard attempts followed by challenger attempts.
  - `13b0601`: Increased ordinary attempts from 8 to 10 and raised the early-stop threshold.
  - `bc8fa2e`: Raised the Python execution timeout from 6 seconds to 8 seconds.
  - `ac67e5f`: Added a second wave of two normal attempts when the first wave produced a singleton top cluster and enough time remained.

## Verification & Adjudication

Experiments that added extra verification, falsification, or candidate adjudication to break ties between plausible answer clusters.

- Total hypotheses: 4
- Outcomes: successful=0, neutral=2, unsuccessful=2
- Included experiments:
  - `0e62036`: Forced one verification turn before accepting a zero-Python final answer.
  - `8457d27`: Forced a second falsification-oriented check for answers reached with fewer than two Python calls.
  - `447f4e2`: Added a low-temperature verifier that woke up when the top answer clusters were close and plausible.
  - `285df5e`: Launched two extra candidate-conditioned adjudicator attempts when first-wave top clusters were close.

## Format, Recovery & Hygiene

Experiments that tried to recover from execution failures, malformed outputs, contradictory finals, or polluted tool context, including retry and clipping paths.

- Total hypotheses: 9
- Outcomes: successful=1, neutral=0, unsuccessful=8
- Included experiments:
  - `2d80db6`: Retried once when the model produced a boxed final that was not a valid integer.
  - `87b73db`: Prompted once for a proper boxed final when analysis mentioned an answer-like integer.
  - `ed2f6d1`: Injected a timeout-recovery prompt after the first Python timeout in an attempt.
  - `172e798`: Let early stop allow one extra assistant turn immediately after Python output.
  - `671a1c0`: Clipped oversized Python outputs before feeding them back into the conversation.
  - `2fb4fbb`: Added passive recovery for composite targets like m+n or m+n+p when prose already contained the needed values.
  - `09a3028`: Added a contradictory-final retry for explicit integer-coercion or competing leading-zero count situations.
  - `332d3b9`: Narrowed the contradictory-final retry to competing computed counts and gave repair attempts a short runway.
  - `c6573ed`: Added a narrow recovery rule for blank counting attempts when clean Python and the assistant's last stated count agreed.

## Specialists & Helpers

Experiments that reserved specialist attempts, added skill catalogs or helper libraries, or changed the control flow that forces exact-tool checks inside those specialist attempts.

- Total hypotheses: 15
- Outcomes: successful=0, neutral=3, unsuccessful=12
- Included experiments:
  - `6e9f7dc`: Replaced force-injected domain skill prompts with an on-demand skill catalog attempts could request explicitly.
  - `e391ebb`: Added hard-coded counting and geometry domain skills to the last two specialist attempts only.
  - `3823292`: Forced specialist attempts to pause after their first reply and produce an explicit branch audit before continuing.
  - `1f4b03d`: Blocked specialist attempts from finalizing on their very first response so the branch audit would always happen.
  - `f1b855e`: Preloaded a small exact-helper library into every sandbox and advertised those helpers globally in the prompts.
  - `1ddf805`: Removed the global helper catalog and instead injected one targeted helper hint after shallow behavior on matching tasks.
  - `d5201fc`: Moved helper guidance into only the last two specialist attempts on matching task families.
  - `ca57c51`: Forced specialist attempts to perform one explicit helper-backed Python check before they could stay textual or finalize.
  - `d01e58c`: Gave helper specialists a short protected runway after the helper follow-up or after helper use.
  - `eca4302`: Narrowed helper specialists to the line-concurrency family and made them compare the two multiplicity mappings explicitly.
  - `4bb694c`: Added line-only helper-specialist control flow that forced the alternate mapping check and recovered the latest helper-backed integer when no explicit final appeared.
  - `83b9624`: Extended the ambiguity-specialist helper control flow to the digit-grid family with convention comparison and recovery.
  - `1c0bac3`: Fixed grid-specialist plumbing so one helper call could recognize both conventions, parse labeled outputs, and preserve repeated unrestricted tails.
  - `76ad91d`: Fixed the grid recovery crash and reran the helper-specialist branch cleanly, exposing an unlabeled pair-order parsing issue.
  - `513a686`: Used the last two attempts as scaling-check specialists for large-parameter counting problems with a protected runway.

## Task-Specific Heuristics

Narrow deterministic shortcuts aimed at a specific puzzle pattern rather than the general solver.

- Total hypotheses: 1
- Outcomes: successful=0, neutral=1, unsuccessful=0
- Included experiments:
  - `48bfa15`: Added a deterministic fallback for the digit-grid counting pattern.
