# v0.2.0 — Workstream E: M1 round-1 prior ablation (parameterization)

m1.round1_auto_fail: true (repo default after this workstream; both arms exercised below)

## What was built

- `org_config.yaml` — new org runtime configuration with `m1.round1_auto_fail`
  (default `true`, preserving v0.1.0 behavior). E1.
- Header rule: every provenance file header records the active value (this file complies;
  `provenance/cfp_report.md` now prints it as well).
- `provenance/m1_prior_note.md` — one-page descriptive note on exactly what prior the
  v0.1.0 rule imposes and why it was originally adopted (no defense, no apology). E2.
- `src/m1_dryrun.py` + `make m1-dryrun` — toy-input dry-run demonstrating the differing
  round-1 behavior of the two values. E3 runnability: the calibration study (Workstream A)
  will run both arms; it is not run here.
- `CLAUDE.md` M1 mechanism text updated to reference the parameter.

## Verdict (Gate E, executable)

Dry-run output, both arms:
- `true`:  round-1 PASS (0 fatal) RECORDED but NOT accepted (rejection prior in effect);
  loop continues to round 2, which is then accepted.
- `false`: round-1 PASS (0 fatal) ACCEPTED; loop exits at round 1.

The parameter exists, is logged in provenance headers, and the two values produce
correctly differing round-1 behavior on the toy input. **Gate E: PASS.**

## Adversary sign-off

- program-manager (config/process change owner): SIGNED — parameter is switchable per run,
  default preserves v0.1.0 behavior, header rule stated in `CLAUDE.md` and exercised here.

## Deviations

None.
