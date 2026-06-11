# Manifest

Index of what this release contains, what each item is, and — critically — what is
**PROVENANCE-ONLY / RETRACTED** and must never be treated as evidence.

## Read-me-first

This release is a **reusable software artifact + an abandonment case study + a
pre-registered gate-calibration study**. The measured component is the calibration study
(`calibration/RESULTS.md`; summarized in `README.md`), bounded by CASE_STUDY §2 L1–L7.
One v0.1.0 simulation result is **RETRACTED** and ships only as a provenance artifact of a
killed line — see the RETRACTED block below; it is unrelated to the calibration results.

## Top-level documents (CC BY 4.0)

| File | What it is |
|---|---|
| `README.md` | Honest overview: what the organization is, how to run it, the five limitations, and the one-line result (it abandoned everything it tried). Not triumphalist. |
| `LICENSE` | CC BY 4.0 for documentation; MIT for code; DOI status (not yet minted). |
| `REPRODUCIBILITY.md` | How a third party inspects/re-runs the org; "the run is the dataset"; reproducibility index; anonymization gate; distribution-plan status. |
| `MANIFEST.md` | This file. |

## Provenance trail (CC BY 4.0) — fully anonymized

| File | What it is |
|---|---|
| `provenance/wf1.md` | WF-1: K1 kill (quant-finance backtest-overfitting transfer), killed at the math level. |
| `provenance/wf2.md` | WF-2: K2 framing pivot; supporting simulation RETRACTED. |
| `provenance/wf3.md` | WF-3: K3 kill (winner's-curse collision); 3 adversary rounds, REJECT. Citation later confirmed SOUND. |
| `provenance/wf4.md` | WF-4: K4 kill (agent-benchmark temporal-validation transfer); 3 rounds, REJECT. Citation later confirmed SOUND. |
| `provenance/wf5.md` | WF-5: K5 kill (time-series data-advantage); frozen gate; structural diagnosis. |
| `provenance/wf6.md` | WF-6: citation audit — 3 of 5 abandonment-citations MISREAD (A3 scope, A4 bandwidth, A5 blank-then-wrong-object); integrity HALT; vehicle fixed to OSS-only. |
| `provenance/wf7.md` | WF-7: A5 re-audit (wrong-object, OVERTURNED); corrected re-read UPHELD the kills on the right sources; both candidates FAIL. |
| `provenance/wf8.md` | WF-8/9: release build; the honesty review caught the headline layer reading more flattering than the body; a bounded first-order fix was applied (this meta-note lives only here, not in the body). |
| `provenance/integrity_halt_retraction.md` | The flagship integrity HALT: the self-policing simulation exhibit failed its own verifier (Limitation W4). |
| `provenance/closeout.md` | Deliberate project close-out: 5 kills, 1 retraction, 1 vehicle downgrade, 0 survivors; the structural lesson. |

## The reusable software artifact

| Item | What it is | Status |
|---|---|---|
| The 38 role definitions (in `.claude/agents/` of the source tree) | the specialist subagents | RETAINED — reusable |
| The orchestration spec (`CLAUDE.md` in the source tree) | the orchestrator's operating manual | RETAINED — reusable |
| Simulation harness modules `wc_*.py` + test suite (source `src/` tree) | the simulation/verification code, **as software** | RETAINED for code reuse only — see RETRACTED block |

---

## ⛔ PROVENANCE-ONLY / RETRACTED — NOT EVIDENCE ⛔

The following items are retained **only** as provenance of a **killed and retracted** line.
They are **NOT findings**, **NOT reproducible claims**, and must **NOT** be cited as evidence.

| Item | Why it is here | Hard label |
|---|---|---|
| The headline simulation result ("the lead is undefined at realistic scale") | shows the system HALTing on its own integrity failure (Limitation W4) | **RETRACTED / UNVERIFIED** — failed its own verifier; tautological data-generating process. Do NOT cite as a finding. |
| The simulation source code `wc_*.py` | retained so the code is inspectable and the retraction is reproducible | **PROVENANCE-ONLY (RETRACTED RESULT)** — the MIT grant covers code reuse; it makes no claim about the validity of the result the code produced. |
| The four figures (`fig_d_vs_gap`, `fig_d_vs_rho`, `fig_kappa_shrinkage`, `fig_viability_map`) | products of the retracted run | **PROVENANCE-ONLY / NOT EVIDENCE** — tied to the retracted result; excluded from the reproducibility index. |
| The headline simulation numbers (e.g. the critical statistic / replication counts) | exist only inside the contradiction that triggered the retraction | **PROVENANCE-ONLY / NOT EVIDENCE** — see `provenance/integrity_halt_retraction.md`. |

> If you re-run the harness, it is **expected to fail** the integrity check on the retracted
> headline parameters. Reproducing that failure confirms the retraction; it does **not**
> reproduce a result. Reporting the retracted numbers as reproduced would be incorrect.

---

## What this release deliberately does NOT contain

- No private dataset, no private-system artifacts, no employer/firm/geo/ticker identifiers.
- No submitted manuscript (a workshop-paper skeleton exists at `paper/`; nothing has been
  submitted anywhere).
- No claim that the v0.1.0 run's own verdicts were correct (that record stays n = 1); the
  measured quantities are the calibration study's, on a seeded corpus
  (`calibration/RESULTS.md`), with the scope of inference stated in CASE_STUDY §5.
- No minted DOI (the repository itself is public since v0.1.0).
- No self-certifying "our rigor works" claim; results are reported with intervals, and the
  flipped M1 default remains unvalidated (CASE_STUDY §2 L5).

---

## v0.2.0 additions (Citation Fidelity Protocol + calibration study)

| Item | What it is |
|---|---|
| `CHANGELOG.md`, `CITATION.cff` | version history; citation metadata |
| `RESEARCH_ORG_SPEC.md` | the hardening layer (renamed from the v0.1.0 file; ROS v3) |
| `org_config.yaml` | org runtime config; `m1.round1_auto_fail` (default `false` since v0.2.0 — informed by the calibration study, not validated; see CASE_STUDY §2 L5) |
| `src/cfp/` + `provenance/citation_cards/` + `provenance/sources/` + `provenance/cfp_*.{md,json}` | Citation Fidelity Protocol: schema, mechanical verifier (`make verify-citations`), 7 retroactive cards, hash-pinned source caches, object-type adversary verdicts |
| `src/m1_dryrun.py`, `provenance/m1_prior_note.md` | M1 prior parameterization (Workstream E) |
| `calibration/` | the pre-registered study: PREREGISTRATION (tag `calibration-prereg-v1`), CORPUS_DESIGN, corpus/ (20 theses), labels_sealed.json + pre-run sha256 commitment, verdicts/ (40), frozen analyze.py, RESULTS.md, DEVIATIONS.md (DEV-1), run_log.json, prereg_check.py |
| `figures/gate_topology.png` + `src/make_topology_figure.py` | gate-topology figure and its source script |
| `paper/calibration_paper.md` | workshop-paper skeleton (not submitted) |
| `provenance/v020_wf{A,B,C,D,E,F}.md` | per-workstream provenance of the v0.2.0 upgrade |

Labels note: `calibration/labels_sealed.json` plaintext entered the repository only in the
analysis commit (`a839626`), after all 40 verdicts were frozen (`71d285b`); before that,
only its SHA-256 commitment was committed. Verify with `make calibration-prereg-check`.
