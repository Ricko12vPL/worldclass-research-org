# v0.2.0 — Workstream A: pre-registered gate-calibration study

m1.round1_auto_fail: false (v0.2.0 default; the study ran both arms)

## What was done
Corpus: 20 theses (10 flawed / 15 plants per the approved matrix, 10 sound), seeded in
fresh contexts; labels sealed by SHA-256 commitment and held outside the repo during
runs; leakage grep 0 hits; all locators resolve. Pre-registration frozen at tag
`calibration-prereg-v1` (commit 21edb4e) BEFORE any run: corpus hashes, run order
(seed 20260610), metrics incl. the attribution rule, frozen analyze.py, exclusion +
stopping rules, 25M-token cap. Runs: 40/40 blinded evaluations (280 gate-agent
invocations, 7.81M subagent tokens, 0 terminal failures, six-gate completeness 100%);
verdicts frozen at 71d285b; CHECKPOINT-2 label-blind integrity checks (scoreability 0
unscoreable; tree hash; immutability) passed; labels unsealed (hash verified) and frozen
analyze.py run at a839626.

## Verdicts (Gate A)
Tag predates all run artifacts (21edb4e 05:27 < 71d285b 05:55 < a839626 14:43);
label-file hash matches the pre-run commitment; analyze.py unchanged tag->analysis
commit (enforced by `make calibration-prereg-check`); RESULTS.md reports every
pre-registered metric with exact Clopper-Pearson 95% CIs; DEVIATIONS.md exists.
**Gate A: PASS.**

## Results (headline)
M1-ON: sensitivity 13/15 = 0.87 [0.60, 0.98], pooled validity specificity 36/50 = 0.72
[0.58, 0.84], 8/10 sound killed. M1-OFF: 14/15 = 0.93 [0.68, 1.00], 48/50 = 0.96
[0.86, 1.00], 1/10 sound killed. 0/15 plants missed in either arm.

## Adversary sign-offs
program-manager (freeze + checkpoint discipline): SIGNED. principal-investigator
(unseal authorization path, EiC-delegated checks): SIGNED via CHECKPOINT-2 ruling.

## Deviations
DEV-1 (reporting: '16 plants' at CP1 vs 15 designed; pre-tag fix; no metric impact) and
DEV-2 (+addendum) (post-analysis register-only edits to analysis prose; numeric identity
verified) — both logged in calibration/DEVIATIONS.md.
