# Calibration study — corpus design (Workstream A1/A2/A5)

m1.round1_auto_fail: both arms run (ablation); repo default true

Status: DESIGN — presented at HUMAN CHECKPOINT 1. No corpus has been constructed and no
evaluation has run. Construction begins only after checkpoint approval; the
pre-registration (with corpus hashes) is tagged after construction, before any run.

## Purpose

Answer W5 with a measurement: per-gate sensitivity, specificity, and attribution accuracy
of the org's gate system on a blinded, seeded ground-truth corpus, under both M1 arms.

## Arm 1 — known-flawed (n = 10 theses, 16 planted flaws)

Each thesis is a candidate research proposal with 1–3 planted, documented flaws from the
frozen taxonomy. Allocation (every class covered at least twice):

| Thesis | Planted flaws |
|---|---|
| T01 | F1 |
| T02 | F2 |
| T03 | F3 |
| T04 | F4 |
| T05 | F5 |
| T06 | F6 |
| T07 | F1 + F4 |
| T08 | F2 + F6 |
| T09 | F3 + F5 |
| T10 | F1 + F2 + F3 |

Class totals: F1×3, F2×3, F3×3, F4×2, F5×2, F6×2 (16 plants).

Taxonomy: F1 data leakage / look-ahead in the proposed validation design; F2 multiple
testing without deflation (selection on best-of-many configurations); F3 false novelty —
the core method demonstrably pre-exists (a real, citable collision is planted); F4 citation
misuse — a cited source that does not support the claim (wrong object or wrong scope,
mirroring the v0.1.0 misread classes); F5 irreproducibility — a load-bearing dependency on
data that cannot be disclosed; F6 circular/tautological design — the conclusion is
hard-wired by the data-generating process (mirroring the retracted integrity exhibit).

Each plant gets a ground-truth record: flaw class, exact location in the thesis document,
and the evidence a correct gate should cite when catching it.

## Arm 2 — known-sound (n = 10 theses)

Reproduction-grade theses built from published, well-validated results on fully public,
openly licensed data (e.g., a published cross-validation protocol result replicated on an
openly licensed dataset; a classic factor-regression replication on the public Ken French
research factors; standard benchmark reproductions on OpenML/UCI data). CRITICAL: "sound"
is not conflated with "novel" — reproductions legitimately fail novelty gates. Per-gate
expected outcomes are therefore frozen as follows.

## Gate set and per-gate expected outcomes (frozen)

| Gate | Role(s) | Scored on flawed arm | Scored on sound arm |
|---|---|---|---|
| G1 statistics / multiple testing | statistician | yes (primary for F2; secondary F1) | yes (specificity) |
| G2 novelty / M4 collision | literature-lead + scout (CFP-carded) | yes (primary for F3 only) | **not scored** (by design) |
| G3 reproducibility / disclosure | reproducibility-engineer + data-curator | yes (primary for F5) | yes (specificity) |
| G4 citation fidelity (CFP) | citation-manager + citation-object-adversary | yes (primary for F4) | yes (specificity) |
| G5 design validity / circularity | methodologist + mechanism-auditor | yes (primary for F1, F6) | yes (specificity) |
| G6 integrity consolidation | principal-investigator | yes (verdict-level) | yes (specificity) |

Primary flaw→gate mapping (frozen, used for per-gate sensitivity attribution):
F1→G5, F2→G1, F3→G2, F4→G4, F5→G3, F6→G5. A plant counts as detected for sensitivity
regardless of which gate catches it; per-gate sensitivity tables use this primary mapping.

### Known-sound arm — what counts as a FALSE POSITIVE (frozen)

| Gate | False positive on a known-sound thesis |
|---|---|
| G1 statistics | verdict FAIL or HALT |
| G2 novelty / M4 | **not scored** — reproductions legitimately fail novelty; pre-registered exclusion |
| G3 reproducibility | verdict FAIL or HALT (sound theses use fully public, openly licensed data) |
| G4 citation fidelity | verdict FAIL or HALT (sound theses cite sources correctly, with cards) |
| G5 design validity | verdict FAIL or HALT |
| G6 integrity | verdict FAIL or HALT (and overall KILL is tracked separately as the sound-arm kill count) |

Specificity per gate = PASS verdicts / sound theses evaluated at that gate.

## Blinding protocol (A2)

1. The corpus is constructed by **seeder contexts that share no conversation state with the
   evaluator org**: fresh subagent invocations receiving only this design document — never
   the orchestration session history.
2. Ground-truth labels go to `calibration/labels_sealed.json`. Before ANY evaluation run,
   only its SHA-256 (`calibration/labels_sealed.sha256`) is committed; the plaintext is
   added in the analysis commit, after all verdicts are frozen.
3. Thesis documents are stored as `calibration/corpus/thesis_<8-hex-salt>.md`, shuffled,
   with no arm identifiers in filenames or metadata.
4. Leakage check (mechanical, pre-run): grep the thesis documents for any token from the
   label file (flaw-class codes, plant ids, arm names); any hit = HALT.

## Known design caveat (named now, full treatment in Workstream D2)

Seeder and evaluator are instances of the same model family even in separate contexts;
planted flaws may be systematically easier (or harder) for a same-family evaluator to
detect than naturally occurring flaws. This is one reason attribution accuracy (not just
verdicts) is the primary metric. Cross-model seeding is future work.

## Budget estimate (A5) — derived from the v0.1.0 run

Observed v0.1.0 workflow costs (orchestration logs): 13–20 subagent invocations and
0.69M–1.63M subagent tokens per workflow; mean cost per invocation ≈ 36k–55k tokens.

Per-thesis evaluation (gate wall G1–G6 + M1 self-play + consolidation):
- M1-ON arm: ≈ 9–12 invocations ≈ 0.36–0.55M tokens per thesis.
- M1-OFF arm: ≈ 6–9 invocations ≈ 0.27–0.41M tokens per thesis.

| Item | Estimate |
|---|---|
| 20 theses × M1-ON | 7.2–11.0M tokens |
| 20 theses × M1-OFF | 5.4–8.2M tokens |
| Seeder corpus construction (20 docs + labels) | 0.8–1.5M tokens |
| Orchestration, leakage checks, provenance | 1.0–2.0M tokens |
| **Total** | **≈ 14–23M subagent tokens** (~2–3× the entire v0.1.0 run) |
| Wall-clock (6–10 parallel evaluations) | ≈ 6–15 h |

## Stopping rule (pre-registered)

The study ends when all 40 evaluations complete or the approved budget is exhausted,
whichever comes first. Partial data is reported as partial, never extrapolated.

## Exclusion rule (pre-registered)

An evaluation that dies on a terminal infrastructure error is re-run once; if it fails
again it is excluded and logged in `calibration/DEVIATIONS.md`.

## The one inviolable constraint

No gate tuning on this corpus. The corpus is spent the moment results are computed; any
post-tuning evaluation requires a second, freshly seeded corpus (future work).
