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
