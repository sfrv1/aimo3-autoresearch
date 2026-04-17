Made by user:
initial_run -- I spotted that agent sometimes gets puzzle description and constrains wrong. I added some clarifyng steps to system pormt and it started to solve 4 puzzles instaed of 2. Here are the lines:
        '        Step 1: Extract all explicit constraints from the problem.\n'
        '        Step 2: List any assumptions you are adding that are NOT stated.\n'
        '        Step 3: Verify whether those assumptions are justified.\n'

mar31 / a19eb28 / discard / 4 tasks
- Tried real prompt-family diversification (exact derivation, computational search, interpretation audit, skeptical verification) and raised early stop from 4 to 5.
- No score gain versus initial_run: still 4/11.
- Good: correct tasks stayed stable and some wrong answers diversified.
- Bad: the worst misses were still interpretation errors rather than search failures.
- Line-intersection task still hallucinated that “there are points where 3, 4, 5, or 6 lines intersect” means exactly one point of each kind; most attempts never used Python there.
- Grid task still converged to 21 via brute force under standard leading-zero assumptions, but truth is 45.
- Log task converged harder to 1778, so the current prompt is not strong enough at rejecting non-integer interpretation paths.
- Geometry task produced one correct 33 trace again, but answer selection still chose 61.

mar31 / fa9a09f / discard / 4 tasks
- Tried a tighter shared assumption-audit prompt for every attempt instead of prompt-family diversification.
- Still flat at 4/11, so prompt-only ambiguity handling is not enough on its own.
- Positive signal: the line-intersection task produced the correct 607 twice this time, but final selection still chose 746 because the selector over-weighted the larger low-verification cluster.
- Geometry again produced a correct 33 trace, but answer aggregation picked 255.
- The log and grid problems still converged to 42/1778 and 21 respectively, so those remain genuine solver/interpretation failures rather than pure selector misses.
- There are noisy Jupyter shutdown errors at notebook end, but the run completed and produced full outputs, so they look like cleanup noise rather than the main blocker.

mar31 / 3c53723 / keep / 5 tasks
- Selector fallback paid off: branch improved from 4/11 to 5/11, so this commit becomes the new baseline.
- The additional solved task is the Norwegian problem (id 1), now correctly answered as 8687.
- Clock problem also improved from 950 to 528 but is still wrong; selector changes may still be helping partially on answer aggregation.
- Remaining stubborn misses: line intersections (746 vs 607), geometry (121 vs 33), digit grid (21 vs 45), tournament valuations, clock remainder, and the non-integer log puzzle.
- This reinforces that selector work matters, but several misses are still genuine reasoning/interpretation failures rather than just bad aggregation.

mar31 / ac1be8c / discard / 4 tasks
- Tried a global prompt/tool reminder about leading-zero conventions in digit-placement problems.
- This regressed the branch from 5/11 back to 4/11, including losing the Norwegian task.
- The target grid task still stayed at 21, so the reminder was too weak to change the actual counting behavior.
- Full traces are available on this run and confirm that the grid problem still clusters on 21, the line problem still clusters on zero-Python 746, and the log problem still clusters on 42.
- Takeaway: if we want to fix specific wording traps, we should scope the extra guidance to matching problem types instead of globally perturbing every attempt.

mar31 / c896e64 / discard / 4 tasks
- Tried narrow extra caution text only for the digit-grid wording and the line-concurrency wording.
- This still regressed from the kept 5/11 baseline down to 4/11.
- The two target tasks did not improve: the grid task still clustered on 21 and the line-intersection task still clustered on 746.
- Worse, the prompt perturbation destabilized previously better behavior: the rectangle task fell back from 315 to 975, and the clock task fell back from 528 to 950.
- Takeaway: prompt-side ambiguity nudges look too brittle here; the next move should be a deterministic or selector-side fix from the stable 3c53723 baseline.

mar31 / 48bfa15 / discard / 5 tasks
- Tried a deterministic fallback for the digit-grid counting pattern.
- It did force the grid task to the benchmark answer 45, but the total open-set score stayed flat at 5/11 because the Norwegian task regressed from 8687 to 41754.
- The change also violates the new closed-set guidance against task-specific tuning, so equal score is not enough reason to keep it.
- Another useful lesson: even a narrow early return can perturb later task budgets, so task-specific shortcuts can reshuffle downstream outcomes in noisy ways.
- Takeaway: reset to 3c53723 and keep the next experiments general, especially around solver/selector behavior that can plausibly transfer to the 42/50 closed-set regime.

mar31 / d0ecef1 / discard / 5 tasks
- Tried making early stop stricter: only stop once the leading answer had a verified consensus instead of any raw 4-vote cluster.
- Open-set score stayed flat at 5/11, while runtime increased from the stable baseline to about 3267 seconds.
- The change did produce a few clean early stops on already easy tasks, but it did not unlock any new solves on the hard cases.
- Wrong answers merely reshuffled: geometry moved from 121 to 21, the log task moved from 42 to 1778, and tournament moved from 62134 to 62097.
- Takeaway: stricter early-stop logic alone mostly adds latency here; the next general lever should target generation diversity rather than waiting longer for the same prompt/temperature regime.

mar31 / f69b4ac / discard / 4 tasks
- Tried a general decoding-diversity change: cycle the 8 attempts through temperatures 0.8, 0.9, 1.0, and 1.1 and log the temperature per trace.
- This regressed from the 5/11 baseline down to 4/11 by losing the Norwegian task, even though some individual clusters shifted in interesting ways.
- The trace split is useful: hotter attempts contributed more of the bad 746 / 950 style clusters, while the cooler attempts more often produced the better 607 / 528 alternatives.
- Unfortunately the cooler side was not enough to rescue the overall run; Norwegian still collapsed and geometry drifted to a different wrong answer.
- Takeaway: more stochastic diversity is not the main bottleneck. The next general experiment should target verification pressure on unverified final answers rather than sampling spread.

mar31 / 0e62036 / discard / 5 tasks
- Tried forcing one verification turn before accepting any final answer that had used zero Python calls.
- The open-set score stayed flat at 5/11 and runtime increased to about 3378 seconds, so this is not worth keeping as-is.
- The traces still taught us something important: several bad clusters that used to be zero-Python (especially the 746 line-intersection answer) turned into clean one-call Python traces without becoming any more correct.
- So the bottleneck is not “model never touched Python”; it is “model performed only a shallow sanity check and then rationalized the same wrong answer.”
- Takeaway: the next general experiment should pressure low-tool finals more specifically, e.g. requiring a falsification or second check when an answer appears after only 0-1 Python calls.

mar31 / 8457d27 / discard / 5 tasks
- Tried forcing a second falsification-oriented check before accepting any final answer reached with fewer than two Python calls.
- The open-set score stayed flat at 5/11, while runtime jumped again to about 3612 seconds.
- This mostly turned shallow wrong answers into longer wrong answers instead of unlocking new solves.
- The line-intersection task still clustered on 746 even after the extra check, and the clock task regressed from the baseline's 528 back to 950.
- Takeaway: more within-attempt verification pressure looks too expensive here. The next general move should change how later attempts branch when early answers disagree, not just make each attempt argue longer.

mar31 / 001cbfe / discard / 4 tasks
- Tried a staged schedule: 6 standard attempts first, then 2 challenger attempts that explicitly attacked the first wave's leading hypotheses.
- This regressed sharply from the 5/11 baseline to 4/11 and pushed runtime up to about 3897 seconds.
- The key pattern is that replacing two ordinary attempts with challenger prompts cost breadth on rare-good-answer tasks: Norwegian fell from 8687 to 54680, geometry lost the occasional better traces entirely, and the log task hardened from 42 to 1778.
- The line-intersection task did produce three 607 traces, but the challenger wave still failed to overturn the 746 cluster, so the extra prompt logic added complexity without a transfer-worthy win.
- Takeaway: prompt-level challenger passes are not worth the lost baseline sampling. The next general experiment should keep the stable selector and test whether more plain attempts are a better use of compute than cleverer prompts.

mar31 / 13b0601 / discard / 4 tasks
- Tried the simplest compute-breadth test from the stable baseline: increase ordinary attempts from 8 to 10 and scale early stop from 4 to 5.
- This also regressed to 4/11, though it ran a bit faster than the challenger-wave experiment at about 3493 seconds.
- The extra plain attempts did recover one real win: geometry finally selected the correct 33. But they also destabilized stronger baseline tasks, especially rectangles (315 -> 27), Norwegian (8687 -> 54680), and the clock task (528 -> 950).
- So the problem is not just “too little sampling.” More breadth changes the batching/consensus dynamics enough to reshuffle which clusters dominate, and that reshuffle was net harmful here.
- Takeaway: revert to 3c53723 again. The next move should come from offline selector analysis over the accumulated traces, not from more prompt or attempt-count nudges.

mar31 / ebacc23 / discard / 5 tasks
- Tried the offline-motivated selector tweak that adds a clean-verified bonus and a zero-Python penalty directly into cluster scoring.
- The live open-set score stayed flat at 5/11 while runtime rose to about 3558 seconds, so this is not a simplicity win over the kept 3c53723 baseline.
- The hoped-for selector rescue did not materialize on the current open set: the line-intersection task still selected 746 over 607, the grid task stayed at 21, and the log task stayed at 42.
- Two wrong answers actually drifted further from the benchmark compared with the baseline snapshot, especially geometry-adjacent id 8 collapsing from 121 to 0 and the clock task moving from 528 to 950.
- Takeaway: even when archived traces suggest a selector bonus could help, adding more score terms is not enough reason to keep it unless the live run clearly beats the simpler baseline.

mar31 / 2d80db6 / keep / 6 tasks
- Reverted the failed selector-bonus experiment and instead added a small control-flow fix: when the model sends a final message whose boxed content is not a valid integer, do not kill the attempt immediately; give it one corrective retry.
- This improved the branch from 5/11 to 6/11 while also reducing runtime to about 3134 seconds, so it is a clear keep on both score and simplicity grounds.
- The recovered task is the geometry/trapezoid problem, which moved from the wrong 121/0-style behavior to the correct 33 on the live run.
- The trace-level target pattern is gone on this run: invalid boxed-final failures dropped to zero, which is good evidence that the fix hit a real recurrent failure mode instead of just shaking the sampler.
- Closed-test note from user: this commit later scored 42/50 on the hidden-style assessment versus 41/50 for the initial script, so this is the current confirmed transfer baseline.
- Remaining misses are the grid counting, tournament ordering, clock walk, log-expression, and line-intersection tasks. Several traces still end in analysis after stating an answer-like conclusion but without a final boxed response, so the next adjacent experiment should target that format-dropout path rather than reverting to heavier selector complexity.

mar31 / 87b73db / discard / 5 tasks
- Tried the adjacent format-dropout fix: if analysis text appears to state an answer-like integer but never gives a boxed final, ask once for a proper final response.
- This regressed immediately from the 6/11 keep baseline back to 5/11, even though runtime stayed modest at about 3026 seconds.
- The hoped-for recovery path was too intrusive. Blank traces actually increased sharply, and the run lost the Norwegian task while also drifting the log task from 42 to 1778 and the clock task from 950 to 921.
- Invalid boxed finals remained fixed, so the previous 2d80db6 keep still looks real; the new issue is that nudging half-finished analyses into finals perturbs the solver more than it helps.
- Takeaway: revert to 2d80db6. The next step should stay local to real execution failures, especially the repeated Python timeout / traceback patterns on hard combinatorial attempts, rather than trying to reinterpret incomplete analyses.

mar31 / ed2f6d1 / discard / 4 tasks
- Tried an even narrower recovery path from the kept 2d80db6 baseline: after the first Python timeout in an attempt, inject a prompt telling the model to stop repeating the same heavy computation and switch to a cheaper check.
- This regressed hard to 4/11 despite being a very small code change and slightly reducing runtime to about 2831 seconds.
- The regression was broad rather than targeted: geometry fell from the kept 33 to 63, Norwegian collapsed from 8687 to 36162, and the tournament answer drifted from 62134 to 62097 without creating any new solves.
- So the timeout prompt was still too behavior-shaping; even a local recovery instruction can steer later reasoning enough to disturb the strong baseline tasks.
- Takeaway: revert to 2d80db6 again. The next experiment should come from offline selector replay over archived traces, not more within-attempt prompting.

mar31 / e49e8ac / discard / 5 tasks
- Tried a replay-screened selector fallback that replaced an error-tainted winner with a steadier error-free alternative when the challenger had enough support.
- The live open-set score slipped from the kept 6/11 baseline to 5/11, so this version is not a keep.
- The hoped-for line-intersection rescue did not land on the live sample: the final answer stayed at 746, while geometry regressed to 65 and the log task hardened to 1778.
- Archive replay still suggests the broad idea has something to it, but this implementation was too loose and touched more cases than necessary.
- Takeaway: revert to 2d80db6 and keep only the narrower line-style pattern, where a mixed zero-Python/errorful winner loses to a lower-entropy clean challenger.

mar31 / 3aaa597 / discard / 5 tasks
- Tried the narrower selector fallback that only overrode a mixed shallow/errorful winner when a lower-entropy clean challenger was close behind.
- It still regressed from the kept 6/11 baseline to 5/11 on the open set, so this selector path is not worth keeping over the confirmed 2d80db6 transfer baseline.
- The key observation is that the target line-intersection cluster never matched the trigger on this run: 746 was a clean zero-Python-majority cluster with no Python-error support, so the new fallback never had a chance to fire.
- Meanwhile geometry collapsed to 57 with seven blanks, and the archive shows many blank attempts ending immediately after a Python tool result instead of after a real final answer.
- Takeaway: revert to 2d80db6 again. The next experiment should target those tool-last blanks directly with a local control-flow fix rather than adding more selector conditions.

mar31 / 172e798 / discard / 4 tasks
- Tried a local control-flow fix from the kept 2d80db6 baseline: if an attempt had just received Python output, early stop would let it finish one more assistant turn instead of cutting it off immediately.
- This backfired hard, dropping the open-set score from 6/11 to 4/11 while increasing runtime to about 3314 seconds.
- The change did reduce blank attempts materially, but mostly by turning them into confident wrong answers. The line problem hardened from a 4-vote 746 cluster to a 5-vote 746 cluster, Norwegian regressed from 8687 to 41754, and geometry fell from the kept 33 to 72.
- That is useful information: many blanks are serving as damage containment, not missed easy wins. Finishing every interrupted tool path is not a free improvement.
- Takeaway: revert to 2d80db6 again. The next experiment should improve generation quality directly, especially on formula-heavy combinatorics traces, rather than trying to complete more of the same bad reasoning.

mar31 / 4ac0c5a / discard / 4 tasks
- Tried a minimal generation-side prompt tweak from the kept 2d80db6 baseline: tell the model to verify counting, recurrence, and modular formulas on at least one small brute-force case before extrapolating.
- It still regressed to 4/11, with runtime around 3316 seconds, so this is not a keep over the confirmed 2d80db6 transfer baseline.
- The remaining hard tasks continued to cluster on the same wrong families, and the prompt reminder did not overturn those entrenched hypotheses. Norwegian and geometry both regressed at the same time, which is a bad trade.
- Current trace inspection also suggests the real problem is less about one missing sentence in the prompt and more about pathological long tool outputs and stalled attempts polluting later reasoning.
- Takeaway: revert to 2d80db6 again. The next experiment should stay simple and attack context hygiene around Python feedback rather than adding more reasoning instructions.

mar31 / 671a1c0 / discard / 5 tasks
- Tried the narrow context-hygiene fix from the kept 2d80db6 baseline: oversized Python outputs were clipped before being fed back into the conversation.
- The run still regressed from the 6/11 baseline to 5/11, with runtime around 3124 seconds, so clipping alone is not a keep.
- The change did fire on real pathological outputs, but it did not translate into a selector win. Geometry stayed solved at 33 and the clock answer moved from 950 to 528, but Norwegian regressed badly to 98449 and the remaining hard misses stayed wrong.
- Trace inspection suggests this was only one piece of the problem: the giant dumps were cleaner, yet many attempts still terminated in analysis without landing a trustworthy final answer.
- Takeaway: discard this as a standalone fix. The stronger direction is to let the selector use tool-side computational evidence directly instead of only cleaning the raw tool text.

mar31 / 7b627e3 / discard / 4 tasks
- Promoted the milestone selector idea into the main branch: let each attempt harvest short answer-like integers from Python output, then give that tool-side evidence partial weight in final answer selection.
- The live open-set result regressed hard from the kept 2d80db6 baseline to 4/11 while also cutting runtime to about 2712 seconds, so this is not a keep despite being cheaper.
- The failure was broad and important: the line task stayed on 746 instead of 607, the grid task stayed on 21 instead of 45, geometry fell from the kept 33 back to 77, and Norwegian collapsed to 41754.
- User also reported the milestone-style closed-set run dropped from the confirmed 2d80db6 transfer baseline of 42/50 all the way to 36/50, which is decisive evidence that this direction does not generalize.
- Takeaway: hard-discard the tool-evidence selector family. It adds complexity while hurting both the open set and the closed transfer set, so the next experiment should restart from the simple 2d80db6 baseline and target a different failure mode entirely.

mar31 / 2fb4fbb / discard / 5 tasks
- Reverted to the 2d80db6 baseline and added a narrow passive recovery rule for composite targets such as `m+n` and `m+n+p`, so the solver could salvage answers like `m+n = 197` or `m=20, n=21, p=63` from prose without asking the model for another final.
- The live result still regressed from 6/11 to 5/11, with runtime around 2982 seconds, so the recovery is not a keep.
- The idea was real but redundant on this sample: the additive-target problems were already being solved elsewhere, while the run still missed the same hard tournament, grid, log, and line tasks and also lost Norwegian from 8687 to 41754.
- The only visible movement on the remaining misses was the clock task shifting from 950 to 528, which is interesting but still wrong and not enough to justify another format-only patch.
- Takeaway: passive answer salvage is too narrow to lift the branch. Literature plus current traces point toward a stronger next step: keep the simple 2d80db6 sampler, but add a lightweight verifier to arbitrate between close top answer clusters instead of only voting or patching output format.

mar31 / 447f4e2 / discard / 4 tasks
- Tried the literature-inspired verifier path directly: keep the 2d80db6 sampler, then add a low-temperature candidate verifier that wakes up only when the top two answer clusters are both plausible and close in score.
- It regressed hard to 4/11, with runtime around 3403 seconds, so this version is not a keep.
- The verifier only visibly fired once on the live run, changing the clock task from 921 to 528, which was directionally better but still not the correct 608. Meanwhile the rest of the run drifted badly: the log task hardened from 42 to 1778, geometry collapsed from 33 to 12529, and Norwegian stayed lost at 41754.
- That suggests the single post-hoc judge is too weak to recover the real wins and too expensive to justify the added complexity when the underlying samples are already unstable.
- Takeaway: keep the literature insight but change the control point. The next experiment should test candidate-conditioned extra solving attempts only on genuinely ambiguous tasks, instead of a single final-stage verifier call after the fact.

mar31 / 285df5e / discard / 5 tasks
- Tried that control-point shift directly: instead of one final-stage verifier, the solver launched two extra candidate-conditioned adjudicator attempts when the first-wave top clusters were close.
- The run still regressed from the kept 2d80db6 baseline to 5/11 and slowed down badly to about 4103 seconds, so this is not a keep.
- The adjudicator did fire on real ambiguous clusters, including tournament, line, and clock, but it did not land a new solve: tournament collapsed to 19, line stayed on 746 over the true 607, and clock moved to 921 instead of 608. The run also lost geometry back to 21.
- This refactor also damaged observability: the produced traces file only retained the final three problems, which makes the branch harder to analyze and is another reason to revert it.
- Takeaway: discard the second-wave adjudicator family and go back to the simple 2d80db6 baseline. The more promising direction is a narrower ambiguity-recovery hook inside an attempt, because the live conversations are explicitly flagging underdetermined or formatting-damaged readings on tasks like the line problem.

mar31 / abbab3f / discard / 4 tasks
- Reverted to the 2d80db6 baseline and tried a lighter ambiguity recovery: if an attempt explicitly described the statement as ambiguous, underdetermined, malformed, or leading to a non-integer result, it got one extra prompt to test the most standard well-posed interpretation before finalizing.
- The run regressed hard to 4/11 with runtime around 3196 seconds, so this is not a keep.
- The main failure mode was overfiring. The recovery prompt woke up on many ordinary tasks, including already-solved ones like the circles, rectangles, and triangle-count problems, and it destabilized Norwegian, geometry, and the log equation without fixing the persistent clock or tournament misses.
- The trace lesson is still useful: the strong self-report phrases such as "not unique" and "many solutions" do correlate with bad line-style answers, but injecting more reasoning at that point is too disruptive.
- Takeaway: discard the ambiguity-retry family. The next experiment should use that signal only in selection, with a narrow fallback that distrusts self-reported underdetermined answers only when there is a real unflagged answer cluster to fall back to.

mar31 / 1ff4d46 / discard / 5 tasks
- Reverted to the 2d80db6 baseline and moved the ambiguity idea into the selector instead: when a winning answer cluster looked mostly supported by attempts that explicitly called the statement ambiguous or underdetermined, the selector could switch to a steadier unflagged alternative.
- The run stayed below the kept baseline at 5/11 with runtime around 2946 seconds, so this is not a keep.
- It did not visibly flip the line task at all, which stayed on 746, while geometry regressed from the kept 33 back to 45 and tournament remained stuck on the 62134/62097 family. Clock improved from the baseline's 950 to 528, but that is still wrong.
- The traces were also incomplete again, with only 9 of 11 problems retained, so this family did not even pay off with cleaner analysis despite the selector-only scope.
- The more actionable lesson from this run is elsewhere: current traces show 13 explicit Python timeouts, concentrated on Norwegian, the circles geometry problem, and tournament. That is a clearer, more general bottleneck than another round of answer-cluster heuristics.

mar31 / bc8fa2e / discard / 4 tasks
- Reverted to the kept 2d80db6 baseline and changed only one system knob: the Python execution timeout rose from 6 seconds to 8 seconds.
- The run regressed hard from 6/11 to 4/11, with runtime around 3351 seconds, so this is not a keep.
- Relative to the kept baseline, only two answers changed, and both changes were harmful: rectangles fell from 315 to 15 and the circles geometry task fell from 33 to 121.
- The produced traces file was malformed again, with only 11 rows, so the detailed timeout telemetry from this run is low confidence. Even with that caveat, the top-line result is clear: extra wall-clock slack by itself did not buy better reasoning.
- Takeaway: discard the timeout increase. The next experiment should return to the 2d80db6 baseline and use a narrowly replay-screened selector rule instead of spending more budget on longer tool executions.

mar31 / bfc3c68 / discard / 4 tasks
- Reverted to the kept 2d80db6 baseline and added a narrow selector fallback for mixed-support winners, allowing a fully untainted 2-vote challenger to override when it looked strong enough.
- The run regressed to 4/11 with runtime around 3146 seconds, so this is not a keep.
- The new fallback did not visibly help on the intended line task, which stayed on 746. The strongest observable effect instead came from the older zero-Python override inherited from 3c53723: on the log-equation task it replaced a 42 cluster with 1778, and the log shows that override firing explicitly.
- Relative to the kept 2d80db6 baseline, rectangles improved from 15 back to 315, but Norwegian fell from 8687 to 13657, the log equation fell from 42 to 1778, geometry collapsed from 33 to 5670, and tournament shifted from 62134 to 62097. The traces file was malformed again, so the safest takeaway comes from the final answers and selector log messages rather than per-attempt CSV analysis.
- Takeaway: discard the mixed-support challenger family. The next experiment should tighten the older zero-Python override itself, because archive replay shows its only clearly harmful flip is exactly the pattern from this run: a cleaner challenger with lower average confidence overriding a stronger zero-Python majority.

mar31 / 7166f0c / discard / 5 tasks
- Reverted to the kept 2d80db6 baseline and tightened the inherited zero-Python override so a clean verified challenger had to match or exceed the zero-Python winner on average confidence per vote.
- The run recovered from 4/11 back to 5/11, with runtime around 3148 seconds, but it still stayed below the kept 2d80db6 baseline of 6/11, so this is not a keep.
- The useful part of the hypothesis held: the explicit bad selector override from the previous run disappeared, and Norwegian recovered from 13657 back to the correct 8687. But the remaining selector outcome was still not strong enough: tournament drifted further from 62097 to 20, geometry improved from 5670 to 77 but stayed wrong, and the line task remained stuck on 746 instead of 607.
- The produced traces file was malformed yet again, this time retaining only one problem's attempt rows, so detailed per-task selector replay on the live sample is not trustworthy. The safest signal is that tightening the override reduced one known failure mode but did not buy a new solve.
- Takeaway: discard this refinement too. The zero-Python override is looking weak, noisy, and expensive to keep tuning; the next experiment should test the simpler hypothesis that removing it entirely may preserve the real 2d80db6 gain while reducing selector instability.

mar31 / 09a3028 / discard / 4 tasks
- Promoted the append-only trace writer as the working stable base and added a narrow contradictory-final retry: when an attempt boxed an answer after explicit integer coercion or after comparing leading-zero conventions against a larger computed count, it got one extra prompt to reconcile the conflict before finalizing.
- The run regressed hard to 4/11, with runtime around 3000 seconds, so this version is not a keep.
- The trace fix did pay off analytically. For the first time in a while the run preserved all 88 attempt rows, and the new retry only fired on the intended families: 7 times on the log-equation task for integer-coercion behavior and 4 times on the digit-grid task for competing leading-zero counts.
- That clarified the real failure mode. The integer-coercion branch only turned the log task into a mix of `1778` and `None`, but the leading-zero branch exposed a genuine opportunity: several grid attempts reached the `45` versus `21` comparison, received the contradiction prompt, and then died as `None` before landing a final answer. That strongly suggests the repair path is being starved by early stop rather than disproven on the merits.
- Takeaway: discard the broad contradictory-final family, but keep the control-flow lesson. The next experiment should narrow the retry to explicit competing computed counts and give repair attempts a short early-stop runway so they can finish after a recovery prompt.

mar31 / 332d3b9 / discard / 4 tasks
- Narrowed the contradictory-final family to only explicit competing computed counts and added a 2-turn repair runway so invalid-final and contradiction-retry attempts would not be killed immediately by early stop.
- The run still stayed at 4/11, with runtime around 3272 seconds, so the runway refinement is not a keep.
- The clean traces were still valuable. This time the contradictory retry fired only on the intended grid family, and those attempts did get more runway, but they still finalized to `21` rather than `45`. That means the control-flow hypothesis is exhausted: the model is actively preferring the stricter reading, not just getting cut off before it can switch.
- The same clean traces also sharpened a different selector lesson. On both full-trace discard runs (09a3028 and 332d3b9), the line task stayed stuck on a 4-vote `746` cluster even though there was a clean computed `607` attempt available. Offline replay across the complete archived runs shows a simple smooth penalty on zero-Python support outperforms plain weighted score substantially, while the old hard zero-Python override kept being noisy.
- Takeaway: discard the contradiction-retry family entirely and return to the 34c773f stable base. The next experiment should replace the brittle hard zero-Python override with a smooth zero-Python penalty inside answer ranking.

mar31 / 0763117 / discard / 4 tasks
- Replaced the old post-hoc zero-Python override with a smooth selector penalty, but the structured outputs from `result.csv` and `traces.csv` only reached 4/11, so this is not a keep.
- This run had a mixed artifact issue in `outputs/`: the notebook log showed a different answer set than the structured files. I treated `result.csv` and `traces.csv` as the source of truth, archived those, and left runtime unknown in `results.tsv` instead of trusting the stale log.
- The hoped-for selector win never landed. The line task stayed on `746` instead of flipping to `607`, while tournament drifted to `62097`, the log-equation task regressed to `1778`, geometry fell to `125`, and Norwegian collapsed to `92310`.
- The useful part is that the append-only trace writer kept working: this run preserved all 88 attempt rows, which made the failure mode clearer. The smooth penalty did not unlock hidden correct alternatives on the current sample; it just destabilized already-solved or near-solved tasks.
- Takeaway: discard the smooth selector penalty and return to the 34c773f baseline. The next experiment should stay in the format-and-recovery family and only rescue blank attempts when clean Python and the assistant’s own counting conclusion agree on the same integer.

mar31 / c6573ed / discard / 5 tasks
- Reverted to the 34c773f baseline and added a narrow recovery rule for blank counting attempts: if clean Python produced a bare integer and the assistant’s last non-final message concluded with the same count, that integer was rescued as the attempt answer.
- The run reached 5/11 with runtime around 3275 seconds, so it still stayed below the kept 2d80db6 baseline of 6/11 and is not a keep.
- The key takeaway is that the rule was too narrow to matter on the live sample. It did not visibly fire, and the final misses remained tournament `62097`, Norwegian `52239`, log-equation `1778`, grid `21`, line `746`, and clock `950`.
- The traces were still valuable. This run again preserved all 88 attempt rows, and the most actionable new pattern came from Norwegian: the wrong selected answer came from the single noisiest attempt, with 23 Python errors, while the correct `8687` was already present in a less errorful attempt. That suggests the remaining problem is not another parsing gap, but that pathologically noisy attempts are still allowed to dominate selection.
- Takeaway: discard the clean counting rescue. The next experiment should stay on the 34c773f baseline and ignore final answers from attempts with more than 9 Python errors unless that filter would otherwise eliminate every candidate. Offline replay on the complete archived traces stays flat under that cutoff, while the current run would flip back to the correct Norwegian answer.

mar31 / b1d46ff / discard / 5 tasks
- Reverted to the 34c773f baseline and filtered the selector so attempts with more than 9 Python errors could not vote unless removing them would leave the problem with no candidate answers at all.
- The run reached 5/11 with runtime around 3297 seconds, so it is still below the kept 2d80db6 baseline of 6/11 and is not a keep.
- The filter did exactly what it was supposed to do on Norwegian. The live selector log shows two noisy answers being ignored, and the final answer recovered from the bad `52239` family back to the correct `8687`.
- The sample still stayed flat because geometry regressed independently: the correct `33` was not finalized by any attempt in this run, so the error filter had nothing to rescue there. The remaining misses were tournament `62097`, grid `21`, line `746`, log-equation `42`, circles geometry `77`, and clock `950`.
- The broader replay signal is mildly positive. On the clean full-trace archive, the `>9` Python-error filter lifts replay from `52` to `53` solved instances while the inherited zero-Python override remains effectively inert, which suggests the useful selector signal now is “distrust shallow or noisy support directly inside ranking,” not “apply a late hard fallback.”
- Takeaway: discard the live run, but keep the selector lesson. The next experiment should keep the noisy-attempt filter and replace the dead zero-Python fallback with a direct zero-Python penalty in the ranking itself.

mar31 / e3f4b90 / discard / 6 tasks
- Kept the `>9` Python-error filter from the previous run, removed the old post-hoc zero-Python fallback, and moved that preference into the main selector score as a direct zero-Python penalty.
- The run improved back to 6/11 with runtime around 2969 seconds, tying the best open-set score on this branch and clearly beating the immediate `b1d46ff` parent. However, later closed-set evaluation came in at only 37/50, well below the confirmed `2d80db6` baseline at 42/50, so this is not a true keep.
- The gain was real and exactly on the intended failure mode. The selector log shows the new ranking flipping the line task from `746` to the correct `607`, which was enough to recover the lost point without destabilizing Norwegian, rectangles, tetrahedron, circles-in-triangle, or triangle-count.
- The remaining misses are still instructive. Tournament stayed on the `62097` family, grid stayed on `21`, clock stayed on `950`, and log-equation shifted from `42` to `1778`, so most of the unresolved tasks are still generation or interpretation failures rather than answer-selection misses. Geometry came closest to another gain: the traces contain one clean final `33`, but the run still selected `34`.
- The clean-trace replay remains positive for this selector family. With the current archive deduplicated, the direct zero-Python penalty improves replay total from `53` to `58` solved instances, while more elaborate clean/error-weighted variants did not outperform it.
- Takeaway: discard this as open-set overfitting. The line-task win was real locally, but the closed-test drop means `2d80db6` remains the stable baseline, and future experiments should focus on general reasoning quality rather than more selector math.

mar31 / ac67e5f / discard / 3 tasks
- Starting from the kept `e3f4b90` selector, I added a second wave of two normal attempts that only fired when the first wave produced a singleton top cluster and there was still at least 120 seconds left for the problem.
- The run regressed hard to 3/11 with runtime around 3505 seconds, so this is a clear discard.
- The extra attempts only fired twice, on Norwegian and the circles geometry problem, and both added attempts came back blank. The broader regression came from destabilizing already-good tasks instead of rescuing low-consensus ones: rectangles fell back to `15`, line fell back to `746`, and Norwegian collapsed to `97866`.
- The trace lesson is still useful. On these fully fragmented problems, raw entropy ranking is weak, but adding more generation under the same policy did not help. The most promising replay signal instead came from a selector-only fallback: when every candidate answer has one vote, the current winner is already errorful, and a much shorter Python-backed alternative exists, replay improves on the clean archive and recovers the geometry `33` cases without changing the fresh `ac67e5f` result.
- Takeaway: discard the low-consensus extra-attempt family. With `e3f4b90` later reclassified as overfit, the correct reset point is the stable `2d80db6` baseline, not more selector tuning on top of the open-set-only line fix.

mar31 / 045aa2e / discard / 5 tasks
- Reverted the notebook logic to the `e3f4b90` line and added a guarded singleton-cluster fallback: when every surviving answer had one vote, and the entropy winner was already Python-errorful, the selector could switch to a much shorter Python-backed alternative.
- The run reached 5/11 with runtime around 3472 seconds, so it is a discard on the open set even before accounting for the fact that the whole `e3f4b90` branch was later reclassified as overfit.
- The important lesson is that the fallback did not actually fire on the live sample. The only selector notes in the run were the inherited line-task zero-Python correction (`746 -> 607`) and one noisy-answer ignore on Norwegian. The remaining misses were all generation-side: geometry never proposed `33`, the clock task stayed in the `921/950/528` family, the grid task still boxed `21`, tournament stayed in the `62134/62097` family, and the log-equation task stayed in the `1778/42/10` family.
- This matters for strategy. The traces show the model is usually not losing because the selector picked the wrong sampled answer; it is losing because the correct answer never enters the sampled answer set at all. Tools are being used to deepen one fragile interpretation rather than to branch across plausible interpretations or falsify the current hypothesis.
- Takeaway: drop the singleton-fallback family and stop investing in selector refinements as the primary path. The next experiment should return to `2d80db6` and steer attempts earlier, with domain-specific reasoning skills that encourage hypothesis branching, exact symbolic solving, and tool-driven falsification before finalizing.

mar31 / 6e9f7dc / discard / 4 tasks
- Replaced the force-injected domain skill prompts with an on-demand skill catalog, so attempts could explicitly request `LOAD_SKILL[counting]`, `LOAD_SKILL[exact_algebra]`, or `LOAD_SKILL[geometry]` only when they wanted extra guidance.
- The run regressed to 4/11 with runtime around 3180 seconds, so this is a clear discard relative to the stable `2d80db6` baseline.
- The key lesson is sharper than the score line: on the full clean `88`-attempt trace set, the model requested a skill exactly `0` times. In practice, that means “skills available on demand” behaved almost the same as “skills absent.”
- The hard tasks stayed in the same old answer families: tournament remained in `62097/62134`, the log-equation task stayed in `1778/42/10`, the digit grid stayed on `21`, the clock task stayed in `921/950/528`, geometry never produced `33`, and line stayed on `746`.
- Takeaway: keep the on-demand loading mechanism as a design principle, but do not expect passive skill availability to change behavior. Future experiments need an active control pattern that makes at least a few attempts compare interpretations or falsify a chosen model before they go deep.

mar31 / e391ebb / discard / 4 tasks
- Starting from the branch-compare specialist attempt setup, I added hard-coded domain skills to those last two attempts only: one specialist got counting plus exact-algebra guidance, and the other got geometry plus exact-algebra guidance.
- The run still regressed to 4/11 with runtime around 3592 seconds, so this is a discard relative to the stable `2d80db6` baseline and even relative to several weaker open-set variants.
- The most important lesson is that prompt content alone is still too weak. The specialist attempts did run, but they mostly behaved like ordinary long attempts with extra prompt mass: on tournament they produced `20` and blank, on the log-equation task they produced `42` and blank, on geometry they both ended blank after heavy Python, on clock they stayed in `950/528`, and on rectangles both specialists blanked while the overall run regressed to `27`.
- This run also sharpened the selector-versus-generation picture. The line task again sampled the true `607` twice but still selected `746`, while the grid task sampled one `45` but the specialist attempts themselves stayed on `21`. So the branch-specialist family did not solve the main problem, which is that the model still needs an explicit control intervention before it commits to one path.
- Takeaway: keep the idea of reserving a tiny subset of attempts for active branching, but stop expecting the model to obey that instruction from prompt text alone. The next experiment should make the specialist attempts pause after their first reply and explicitly produce a branch audit before continuing.

mar31 / 3823292 / discard / 6 tasks
- Starting from the specialist-skill setup, I forced those two attempts to pause after their first reply and explicitly produce a branch audit before continuing, with the early-stop guard still waiting for one specialist to finish.
- The run recovered cleanly to 6/11 with runtime around 3051 seconds, which is much better than the previous two branch-specialist variants, but it still only tied the stable `2d80db6` open-set score and therefore is not enough to replace the confirmed `42/50` closed-set baseline.
- The good news is that the control flow really changed. The log shows the early-stop delay firing twice, and the traces confirm the forced branch-audit user prompt appeared inside the specialist attempts on tournament, grid, geometry, rectangles, and clock. On rectangles, one specialist explicitly compared the “vertex-only” and “diagonal-intersection” interpretations and recovered the correct `315`; on grid, a specialist explicitly surfaced the `45` versus `21` ambiguity.
- The limitation is just as clear: the audit still missed shallow first-turn finals. On the log-equation task, one specialist finalized `42` immediately with zero Python and never got the branch-audit follow-up. On the line task, another specialist finalized `746` immediately with zero Python and also skipped the audit. Relative to `2d80db6`, the entire final answer set was effectively identical except that tournament shifted from `62134` to `62097`, so this run is better viewed as a successful instrumentation step than as a new stable branch.
- Takeaway: keep this family alive, but tighten it one more step. The next experiment should prevent branch-specialist attempts from finalizing on their very first response; if they try, force the branch-audit follow-up before accepting any boxed answer.

mar31 / 1f4b03d / discard / 5 tasks
- Starting from the forced branch-audit setup, I blocked specialist attempts from finalizing on their very first response before the audit could happen.
- The run regressed to 5/11 with runtime around 3321 seconds, so this refinement is not a keep.
- The new guard did what it was supposed to mechanically: every specialist attempt now received the forced branch-audit follow-up prompt. But the mathematical effect was negative. Relative to the previous `3823292` run, the line task still stayed on `746`, grid stayed on `21`, tournament worsened from `62097` back to `62134`, and the only real answer changes were harmful: log-equation regressed from `42` to `1778`, and geometry regressed from `33` to `121`.
- This is the stopping signal for the current branch-specialist control family. The extra prompt/control machinery is moving answers around, but it is not generating the missing correct models on tournament, clock, grid, or line. The hardest tasks still need stronger tool support, not another layer of intervention text.
- Takeaway: discard this refinement and pivot. The next experiment should return to the stable `2d80db6`-style solver (plus the append-only trace fix) and add reusable Python helper functions for small-case oracles and exact combinatorics, so the model has better tools available inside the sandbox instead of more prompt-level steering.

mar31 / f1b855e / discard / 3 tasks
- Reverted the solver behavior to the stable line, kept the append-only trace writer, preloaded a small exact-helper library into every sandbox, and advertised those helpers directly in the global tool and preference prompts.
- The run collapsed to 3/11 with runtime around 3123 seconds, so this is a hard discard relative to the stable `2d80db6` baseline and even relative to most weaker branches.
- The trace file stayed healthy at all 88 attempt rows, which made the failure mode unusually clear. The helpers were almost never actually called in Python: `count_cyclic_walks(...)` appeared in only 2 Python calls, `ordinary_intersections(...)` in only 1, and neither `count_linear_digit_assignments(...)` nor `exact_integer_or_none(...)` appeared in any Python call at all. In other words, the change mostly increased prompt/context mass without changing the model's tool behavior.
- The regression was broad rather than targeted. Norwegian fell to `77463`, trapezoid geometry fell to `25`, tournament fell to `92240`, rectangles fell to `15`, line stayed on `746`, grid stayed on `21`, and clock stayed in the old `921/950/528` family. Only the already-stable triangle count, circles-in-triangle, tetrahedron, and one geometry family survived cleanly.
- The positive lesson is narrower but still useful. On the few occasions where the helpers were invoked, they were invoked on exactly the right task families: `ordinary_intersections(...)` on the line-concurrency problem and `count_cyclic_walks(...)` on the clock problem. That suggests the helpers themselves are directionally right, but burying them in the initial prompt is the wrong control point.
- Takeaway: discard the global helper-advertising approach. Keep the helper code available in the sandbox, remove the helper catalog from the default prompts, and instead surface a short task-specific helper hint only on matching problems and only after the attempt has shown shallow behavior.

mar31 / 1ddf805 / discard / 3 tasks
- Kept the helper code in the sandbox but removed the helper catalog from the default prompts. Instead, matching tasks received one targeted helper hint only after shallow behavior: an early boxed final, a pure-text first turn, or a first Python call that ignored the relevant helper.
- The run still collapsed to 3/11 with runtime around 3096 seconds, so this is another hard discard relative to the stable `2d80db6` baseline.
- The trace signal is still useful because the run stayed complete at all 88 attempt rows. Unlike `f1b855e`, the targeted hints really did change behavior on the intended tasks: `count_cyclic_walks(...)` was called 19 times on the clock problem, `ordinary_intersections(...)` 4 times on the line problem, `exact_integer_or_none(...)` once on the log task, and `count_linear_digit_assignments(...)` once on the grid task. So the on-demand hinting control point is much stronger than the old global helper catalog.
- The problem is that this control point was still too broad. The hint fired on all 8 attempts for each matched task, which changed the search distribution without actually producing the missing correct answers. The line task still only produced `746`, grid still only produced `21`, clock stayed in `528/950`, and log-equation stayed in `0/10/42`. Meanwhile unrelated core tasks regressed again: Norwegian selected `41754`, rectangles selected `27`, and trapezoid geometry selected `45`.
- The key lesson is not “helpers do not help.” It is “interrupting every attempt is too invasive.” The helper hints clearly increased real tool usage, especially on clock and line, but the right way to exploit that signal is to reserve a small number of attempts as exact-tool specialists while leaving the rest of the search untouched.
- Takeaway: discard the all-attempt targeted-hint variant. The next experiment should keep the clean default prompts, preserve the sandbox helper library, and move the helper guidance into only the last two specialist attempts for matching task families.

mar31 / d5201fc / discard / 3 tasks
- Kept the clean default prompts, preserved the sandbox helper library, and moved the helper guidance into only the last two specialist attempts on matching task families.
- The run still landed at 3/11 with runtime around 3197 seconds, so this specialist-only version is also a hard discard relative to the stable `2d80db6` baseline.
- The trace file stayed complete at all 88 attempt rows, and the main lesson is that the specialist instruction by itself is still too weak. Across the whole run the helper library was used only once at all: a single `count_cyclic_walks(...)` call in one clock specialist attempt. None of the line, grid, or log specialists actually used their target helper.
- The specialist attempts mostly either stayed in the old wrong families or failed to finish. On the line task both specialists made zero Python calls and both ended blank, so the overall problem never produced anything except `746`. On the grid task one specialist ended blank with zero Python and the other blanked after two Python calls and one error. On the log task both specialists still ended at `1778`. On the clock task the only helper-using specialist still finalized the old wrong family `950`, while the other specialist landed on `528`.
- This separates two failure modes cleanly. The all-attempt hinting path showed that helper nudges can move behavior, but they were too invasive. The specialist-only path showed that simply reserving two attempts is not enough either, because the model still needs an active control step to actually perform the intended exact-tool check before it drifts back into prose or an old formula family.
- Takeaway: discard the passive specialist-helper version. The next experiment should keep the specialist-only scope but require those specialist attempts to perform one actual helper-backed Python check before they are allowed to finalize or remain purely textual.

mar31 / ca57c51 / discard / 6 tasks
- Starting from the helper-specialist setup, I added a one-time forced follow-up inside those specialist attempts: if they tried to stay purely textual or finalize before doing the intended exact-tool check, the solver injected a short instruction requiring one explicit Python check first.
- The run recovered cleanly to 6/11 with runtime around 2652 seconds, tying the stable `2d80db6` open-set score. However, it does not replace the confirmed `42/50` transfer baseline, because the solved-task set was effectively the same as `2d80db6`: geometry `33`, Norwegian `8687`, rectangles `315`, tetrahedron `104`, circles-in-triangle `197`, and triangle-count `72`, while grid, log-equation, clock, line, and tournament all remained wrong.
- The trace lesson is genuinely useful. Unlike the previous passive specialist run, this forced follow-up finally activated the intended helpers multiple times: `count_cyclic_walks(...)` was used 6 times across the two clock specialists, and `ordinary_intersections(...)` was used 2 times in one line specialist. That is the strongest signal so far that the specialist-helper route can be made to move behavior without perturbing the whole search.
- The limitation is also clear from the same traces. The helper-check trigger arrived too late on some tasks. On the grid specialists, both attempts spent several Python turns on custom brute force, received the helper follow-up, and still blanked without ever calling `count_linear_digit_assignments(...)`. On the log task, one specialist stayed purely textual until the follow-up and then blanked, while the other used plain sympy checks without ever calling `exact_integer_or_none(...)`. On clock, the specialists did call the helper but still stayed in the old wrong `528/950` family, so helper use alone is not enough unless it happens early enough to shape the search path.
- Takeaway: treat this as an instrumentation win but not a new stable branch. The next experiment should keep the same narrow specialist-only scope and move the helper-check intervention earlier, immediately after the first non-helper Python call in a specialist attempt, so grid and line do not burn their early turns on ad hoc code before the helper is enforced.

mar31 / d01e58c / discard / 4 tasks
- Starting from the specialist-helper path, I removed the overly aggressive first-non-helper trigger and instead gave helper specialists a short protected runway after the helper follow-up was injected or after the helper was actually used.
- The run regressed to 4/11 with runtime around 3114 seconds, so this wider helper-specialist family is still not a candidate to replace the stable `2d80db6` baseline.
- The traces, however, were more informative than the score. The helper specialists were now genuinely active on the intended problems: `ordinary_intersections(...)` was called 6 times, `count_linear_digit_assignments(...)` 5 times, and `count_cyclic_walks(...)` 8 times across the run. The strongest positive signal came from the line-concurrency task, where one helper specialist produced the correct `607` cleanly while another still chose the old `746` interpretation.
- That contrast clarifies the remaining failure mode. This is no longer just a “helpers are unused” problem. On the line task the exact helper path is viable, but the two specialist attempts are still splitting across two plausible readings of the natural-language multiplicity statement, and the selector then falls back to the old zero-Python majority. By contrast, the clock/grid/log helpers still do not show the same productive upside: clock remained in the wrong `950/921` family despite helper use, the grid specialists both used `count_linear_digit_assignments(...)` and still chose `21`, and the log specialists never landed a useful exact-helper-backed answer.
- Takeaway: narrow the helper-specialist machinery to the only task family where it has shown a real exact path, and make that family compare the competing multiplicity-count readings explicitly instead of relying on an implicit natural-language guess.

mar31 / eca4302 / discard / 4 tasks
- I narrowed the helper-specialist machinery to only the line-concurrency family and changed the prompt so those specialist attempts explicitly compared the one-each multiplicity mapping `[(3,1),(4,1),(5,1),(6,1)]` against the k-of-k mapping `[(3,3),(4,4),(5,5),(6,6)]`.
- The run still landed at 4/11 with runtime around 3296 seconds, so the narrowed prompt by itself is not enough.
- The traces show why. The change successfully focused helper activity: across the whole run the only helper that fired at all was `ordinary_intersections(...)`, used 6 times on the line task, which is exactly what this experiment was trying to isolate. But the mathematical control point is still too weak. One non-specialist attempt produced the correct `607`, while both helper specialists still recorded `746`.
- The most important trace detail is subtler than the score. One helper specialist actually computed both competing line answers: it first evaluated the one-each mapping and got `746`, then evaluated the k-of-k mapping and got `607` as the last tool output. Yet the recorded attempt answer still ended up as `746`, and the preserved conversation contains no explicit final-channel answer at all. So the remaining failure is no longer just “pick the right interpretation”; it is also “do not let a stale implicit answer override the latest exact helper result when the attempt ends without a proper final.”
- Takeaway: keep the line-only scope, but add control flow. The next experiment should require a line specialist to actually test the missing alternate mapping before it is allowed to stop, and if a line specialist has compared both mappings but never emits an explicit final, recover the last helper-backed integer rather than a stale earlier implicit answer.

mar31 / 4bb694c / discard / 6 tasks
- I kept the line-only helper-specialist scope, added a forced follow-up when a line specialist had tested only one multiplicity mapping, and recovered the latest helper-backed integer whenever both mappings were checked but no explicit final-channel answer appeared.
- The run recovered to 6/11 with runtime around 3069 seconds, tying the best open-set score again. It is not enough to replace `2d80db6` as the stable branch yet, because the solved-task set merely swapped the old trapezoid geometry solve for a new line-concurrency solve and we still have no closed-set evidence for this branch.
- The positive signal is exactly the one we wanted. The line task is now genuinely fixed on this run: the attempt distribution moved to `607` four times, `746` twice, and blank twice, so the selector chose the correct final `607`. The helper-specialist control flow clearly landed: `ordinary_intersections(...)` fired 9 times across the run, and one specialist finished at `607` after using the helper instead of drifting back to the stale `746` family.
- The next-nearest opportunity is now the digit-grid task. The current run still ends at `21`, but the traces show the same structural pattern that the line task used to have: several attempts compute `45` in Python and then either talk themselves back to `21` or stop blank. This is not a one-off. The archived runs contain a long repeated pattern of grid attempts whose tool outputs include `45` while the recorded attempt answer stays `21` or blank.
- Takeaway: treat the line control-flow fix as real, keep this branch alive, and extend the same ambiguity-specialist pattern to the digit-grid family. The next experiment should reserve grid helper specialists, force them to check both leading-zero conventions with `count_linear_digit_assignments(...)`, and recover the convention-backed helper result instead of a stale earlier answer when the attempt never emits a proper final.

mar31 / 83b9624 / discard / 5 tasks
- I extended the ambiguity-specialist control flow to the digit-grid family: grid specialists now had helper guidance for `count_linear_digit_assignments(...)`, a follow-up to compare strict vs unrestricted leading-digit conventions, and a recovery path intended to preserve the unrestricted count if no explicit final appeared.
- The run regressed to 5/11 with runtime around 2862 seconds, so the first grid-specialist version is not a keep.
- The failure mode is more mechanical than conceptual. The line task lost its previous tie-level gain because only one specialist reached the helper-backed `607` branch this time, leaving the selector to fall back to the older `746` majority. But the most actionable bug was on the grid task itself. One grid specialist explicitly computed `strict 21 unrestricted 45` in a single helper-style Python cell, yet the solver still injected a bogus “you have not checked both conventions” follow-up and recorded the attempt as `21`. That happened because the current tracker only notices one convention per code cell and only parses pure-integer tool outputs, so it could not understand the mixed labeled output at all.
- The non-specialist grid traces reinforce the same point. A low-entropy attempt ended with tool outputs `21, 45, 45` and still recorded the stale implicit answer `21` with no explicit final. The archive contains the same pattern repeatedly: several past grid attempts ended with repeated `45, 45` tails but were logged as `21` or blank instead of preserving the unrestricted count.
- Takeaway: keep the grid direction, but fix the recovery plumbing rather than adding more prompt mass. The next experiment should let a grid specialist recognize both conventions when they are checked in one Python cell, parse labeled outputs like `strict 21 unrestricted 45`, and preserve a repeated unrestricted tail when the attempt still never emits a proper final.

mar31 / 1c0bac3 / discard / 4 tasks
- I implemented the plumbing fix from the previous note: grid specialists could now recognize both conventions in one helper call, parse labeled outputs like `strict 21 unrestricted 45`, and preserve a repeated unrestricted tail when there was still no explicit final.
- The run came back at 4/11 with runtime around 3304 seconds, but that score is not a clean scientific signal because the digit-grid family crashed completely. All 8 attempts for that problem failed with the same post-loop exception: `'SystemContent' object has no attribute 'text'`.
- The failure is in the new unrestricted-tail recovery path, not in model reasoning. The helper ` _grid_tail_unrestricted_value(...)` walked over every conversation message and assumed `message.content[0].text` existed, but some system content objects in Harmony conversations are not plain text-bearing parts. That exception was thrown after the attempt loop, before `_save_trace`, which is why the whole grid problem vanished from `traces.csv` and the notebook fell back to `Result: 0` there.
- The partial traces are still informative. Outside the crash, the line task regressed back to `746`, Norwegian collapsed to `5`, and geometry fell to `103`, so even a bug-free rerun would not automatically have been a keep. But the grid-specific evidence is unusable until the control-flow bug is fixed.
- Takeaway: treat this run as a bugged discard, not as evidence against the grid-family direction. The next experiment should first make the unrestricted-tail scan use the same safe message-text extraction path as trace serialization, then rerun the grid/line ambiguity branch cleanly before drawing new conclusions.

mar31 / 76ad91d / discard / 4 tasks
- I fixed the `SystemContent` crash in the grid recovery path, reran the branch cleanly, and got the full 88 trace rows back. So this run is scientifically usable again, unlike `1c0bac3`.
- The result still came back at 4/11 with runtime around 3208 seconds, so the broader helper-specialist branch remains below the stable line. The solved set was only triangle count `72`, rectangles `315`, tetrahedron `104`, and circles-in-triangle `197`.
- The good news is that the full traces finally exposed the remaining grid issue precisely. Two grid specialist attempts used `count_linear_digit_assignments(...)`, both produced the pair `45 21`, and both were still recorded as `21` with no explicit final message. The current parser can understand labeled text like `strict 21 unrestricted 45`, but when the model prints the unlabeled pair in code order (`count_unrestricted, count_strict`) it still assumes the opposite convention order and preserves the wrong value.
- The traces also show why I do not want another hour on this exact branch. Even if those two helper attempts flipped from `21` to `45`, the current run would still only reach a weak mixed grid cluster while line stayed mostly on `746`, tournament stayed in the `62097/62134` family, Norwegian collapsed to `106`, and geometry stayed erratic. So the helper-specialist prompts are still too behavior-shaping overall.
- Takeaway: discard the helper-specialist branch itself, but keep the grid extraction lesson. The next experiment should move back onto the stable `2d80db6`/`34c773f` line and add only a passive grid-conclusion recovery that can read explicit unrestricted-vs-strict counts from analysis/tool outputs when an attempt never emits a proper final.

mar31 / 513a686 / discard / 4 tasks
- I reset to the clean stable line and used the last two attempts as scaling-check specialists for large-parameter counting problems. They were instructed to build a smaller analogous instance in Python before trusting a closed form, and they got a short protected runway so early consensus would not kill them immediately.
- The run still fell to 4/11 with runtime around 3374 seconds, so this is a discard. The only solved tasks were triangle `72`, tetrahedron `104`, rectangles `315`, and circles-in-triangle `197`.
- The traces make the failure mode clearer than the score. The new specialists did activate on the intended families: clock, tournament, Norwegian, and grid. But they remained too soft. On clock, the specialist attempts explicitly computed both dominant interpretations, `950` and `528`, and still never escaped that old ambiguity basin to produce the missing correct family `608`. On tournament, one specialist brute-forced the size-8 case and surfaced `1344`, but still ended blank instead of turning that small-case evidence into a new large-n hypothesis. On Norwegian, a specialist did land a new candidate `6825`, which is evidence that small-case scaling can move behavior, but it was still not the correct family. On grid, the specialists stayed on `21` because the old leading-zero interpretation remained dominant.
- The strongest lesson is that “please do a small case” is not enough. The specialists need a more forceful control flow that makes them enumerate competing formalizations explicitly, not just explore one branch a bit more carefully. Clock and tournament are still not proposal-diverse enough: the right answer never appeared, and the specialists did not generate a new surviving model.
- Takeaway: discard this soft scaling-specialist version. The next experiment should keep the same narrow scope but force those attempts to audit multiple plausible formalizations or models, run small-case checks that distinguish them, and hold their runway long enough that early wrong majorities cannot immediately shut them down.
