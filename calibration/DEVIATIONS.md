# Deviations from the pre-registration (calibration-prereg-v1)

Per prereg Section 3/9: every post-tag deviation must be logged here; undeclared
deviations void the study.

## DEV-1 — reporting discrepancy at CHECKPOINT 1: "16 plants" stated, 15 plants designed (class: governance/reporting; metric impact: none; nothing recomputed)

- WHAT: the corpus-design document and the CHECKPOINT-1 presentation stated "16 planted
  flaws". The BINDING allocation table on the same page (T01–T10) has always summed to 15:
  six singles + three doubles + one triple = 6 + 6 + 3 = 15. No 16th plant was ever
  designed, assigned to a seeder, constructed, or lost: the seeder batch instructions
  total 15 assignments; the sealed corpus contains exactly 15 plants matching the table
  row-for-row and class-for-class (F1×3, F2×3, F3×3, F4×2, F5×2, F6×2).
- CAUSE: designer arithmetic error in two prose lines; the table was correct throughout.
- TIMELINE: error introduced at design commit `fb0f2c4`; detected at corpus seal;
  corrected in commit `21edb4e` BEFORE the pre-registration tag
  (`calibration-prereg-v1` → `21edb4e`, 2026-06-11 05:27:38), i.e. before any run.
- WHY IT IS LOGGED HERE: none of the pre-registered exclusion rules (seeder-stage
  exclusion, merge, unscoreable plant) covers a designer arithmetic error, so per the
  Editor-in-Chief's ruling it is recorded as a deviation, even though it is pre-tag and
  therefore not a deviation from the tagged registration itself (the tagged
  pre-registration and all result denominators consistently use 15).
- IMPACT ON METRICS: none. All denominators (15) are correct against the tagged
  registration and the sealed corpus. Nothing was recomputed.

## DEV-2 — post-analysis register edit to two prose strings in analyze.py (class: register; numeric impact: none)

- WHAT: after the analysis commit (`a839626`), the Gate-C register reviewer objected to the
  self-applied adjective "honest" appearing twice in RESULTS prose. The two prose strings
  were edited in `calibration/analyze.py` and RESULTS.md regenerated.
- FREEZE STATUS: prereg Sec. 6 freezes analyze.py between the tag and RESULTS; that
  obligation was honored and verified at the analysis commit (`git diff
  calibration-prereg-v1 a839626 -- calibration/analyze.py` = empty). The executable check
  (`calibration/prereg_check.py`) now pins exactly that window.
- NUMERIC IDENTITY: every proportion and Clopper-Pearson interval in the regenerated
  RESULTS.md is identical to the analysis-commit version (verified by extracting and
  diffing all `x/n = p [lo, hi]` tokens — zero differences). Only the two prose lines and
  the informational header line "repo default at analysis" differ; the header now reads
  `false` because the regeneration post-dates the v0.2.0 default flip — the original
  (`true` at analysis time) is preserved at `a839626`.
- IMPACT ON METRICS: none.

### DEV-2 addendum (round 2)
A third self-applied "honest" token ("(wide, honest) intervals") survived the first edit
due to a failed string match and was removed in a second register-only edit to the same
prose block; RESULTS.md regenerated again; numeric identity re-verified (all `x/n = p
[lo, hi]` tokens unchanged).

### DEV-2 second addendum (register/metadata only)
The regenerated header line "repo default at analysis: false" was itself factually
misleading (the default at analysis time was true). Replaced by two lines: "default at
analysis time: true" / "repo default as of v0.2.0: false (see CHANGELOG)". Numeric
identity re-verified: all `x/n = p [lo, hi]` metric tokens unchanged; the full
numeric-token diff vs the analysis commit shows exactly four additions, all from the new
header metadata ("round1" digit, "v0.2.0" version digits) — no result number changed.
