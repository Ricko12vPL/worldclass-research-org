# Case Study — An Executable-Gate Research Organization: One Abandonment Run and a Pre-Registered Calibration of Its Gates

## 1. Abstract

This document records two connected pieces of evidence about a domain-agnostic,
gate-based multi-agent research organization. First, a single documented end-to-end run
(v0.1.0) in which the organization generated five candidate research directions and
abandoned every one, downgraded its publication vehicle, and retracted its own flagship
integrity exhibit. Second, a pre-registered, blinded calibration study (v0.2.0) that
converts the open question left by that run into a measurement. Across 40 blinded
evaluations of a 20-thesis seeded corpus, the data are inconsistent with a uniformly
rejecting filter (which predicts near-zero specificity and sound-arm kill rates near
one), most clearly in the M1-OFF arm: no planted flaw was missed entirely, and
rejections cited the correct flaw class at the correct location for 13 of 15 plants
(M1-ON) and 14 of 15 (M1-OFF). Its principal finding, stated in the same
sentence pattern that a contrary outcome would have received: the round-1 auto-fail prior
reduced pooled validity specificity from 0.96 [0.86, 1.00] to 0.72 [0.58, 0.84] and
killed 8 of 10 known-sound theses, with no observed sensitivity benefit (0.87 [0.60,
0.98] under the prior versus 0.93 [0.68, 1.00] without it; the intervals overlap), on
this corpus. The limitations in §2
bound every sentence above.

## 2. Limitations (each stated once, here, in full force; everywhere else by reference)

- **L1 — Single organizational run; small-n study with wide intervals.** The v0.1.0
  record is n = 1: it shows the system produced reject and halt outputs on its own work,
  nothing more. The calibration study has 10 theses per arm and 15 plants; every
  proportion therefore carries a wide exact Clopper–Pearson 95% interval (pooled
  sensitivity 13/15 = 0.87 [0.60, 0.98] and 14/15 = 0.93 [0.68, 1.00]; pooled validity
  specificity 36/50 = 0.72 [0.58, 0.84] and 48/50 = 0.96 [0.86, 1.00]). Point estimates
  should not be read more precisely than these intervals permit.
- **L2 — Same-family seeder and evaluator.** The corpus seeder and every evaluator are
  instances of the same model family, in separated contexts. Planted flaws may be
  systematically easier or harder for a same-family evaluator to detect than naturally
  occurring flaws; attribution accuracy is reported partly to bound this concern, and
  cross-model seeding is future work.
- **L3 — Named weak points in the measurement.** Under M1-ON, F5 (irreproducibility) and
  F6 (circularity) were each detected at 1/2 = 0.50 [0.01, 0.99], and G5 (design
  validity) showed specificity 5/10 = 0.50 [0.19, 0.81]; F6 remained at 0.50 under
  M1-OFF. These are the weakest measured cells and are reported as such.
- **L4 — Single-model dependence.** All 38 roles, the orchestrator, the seeder, and the
  evaluators run on one model family; nothing here establishes transfer to other models.
- **L5 — The corpus is spent.** Computing the results consumed the corpus: any gate
  change motivated by them — including the v0.2.0 flip of `m1.round1_auto_fail` to
  `false` — is untested until evaluated on a freshly seeded corpus. The flip is a design
  change informed by results, not a validated configuration.
- **L6 — Historical citation defects.** Three of the five v0.1.0 abandonment citations
  were misread (a convex-hull scope overclaim; a smoothing bandwidth read as a block
  length; a risk metric read as a validation protocol). The same system produced both the
  misreads and the audit that surfaced them, and the three-of-five count required two
  audit passes. The corrected re-read upheld all five abandonments on different,
  correctly read sources (`provenance/wf6.md`, `provenance/wf7.md`).
- **L7 — The retracted exhibit.** The v0.1.0 simulation intended to demonstrate
  self-policing failed the system's own reproducibility verifier and ships retracted,
  provenance-only, excluded from every reproducibility claim (`MANIFEST.md`,
  `provenance/integrity_halt_retraction.md`).
- **L8 — Genre confound between corpus arms (found in independent re-review, 2026-06-12).**
  The two arms were drawn from different document populations: the known-flawed arm
  consists of novel synthetic proposals, while the known-sound arm consists of
  reproduction-grade theses built on canonical published results that announce
  themselves as reproductions in their own text. A gate applying the heuristic
  "familiar reproduction → pass; novel proposal → scrutinize" would therefore score
  high specificity and high raw sensitivity without reading content. Consequences:
  the pooled validity-gate specificity (0.96 M1-OFF / 0.72 M1-ON), the sound-arm
  kill-rate contrast, and the M1 default-flip rationale that rests on them are
  partially achievable without content reading and are downgraded to exploratory;
  the planned fresh-corpus validation of the flip (L5) must use matched-pair arms —
  sound and flawed items from the same generator and genre, differing only in plant
  presence. The inference that the gates are not a uniformly rejecting filter stands
  (a genre heuristic still discriminates; uniform rejection predicts near-zero
  specificity regardless). Attribution accuracy — correct-reason sensitivity, measured
  within the flawed arm against sealed per-plant ground truth — does not compare
  across arms and is unaffected by this confound; it stands as reported, within L2.

## 3. The artifact and the first documented run (v0.1.0)

The artifact is a 39-role organization (38 role files plus an orchestration manual) in
which every role carries an executable pass/fail gate, a named-failure-mode list, a
designated adversary, and authority to halt the pipeline; the operating standard
(`RESEARCH_ORG_SPEC.md`, ROS v3) makes self-certification a defect by construction.

In its first documented run the organization examined five candidate research directions
in sequence and abandoned each at a gate: two on prior-art collisions verified against
the literature, one on a framing that could not be made falsifiable without a private
data dependency, and two on validity grounds. The intended flagship exhibit — a
simulation meant to show the system catching its own error — itself failed verification
and was retracted (L7). The publication vehicle was downgraded from a methods paper to
this release. The citation record beneath three of the five abandonments was later found
defective, and the abandonments were re-grounded on corrected sources (L6). The run's
provenance trail (`provenance/wf1.md`–`wf8.md`, `closeout.md`) records each verdict,
sign-off, and correction.

## 4. What v0.2.0 changes

**Citation Fidelity Protocol (CFP).** Citation fidelity moved from post-hoc audit to
write time: every citation supporting a kill, claim, or collision verdict must ship as a
card carrying a verbatim anchor (string-matched against a SHA-256-pinned cached source),
a `claimed_object_type`, and explicit `scope_conditions` — the two fields that target the
v0.1.0 misread classes — adjudicated card-by-card by a dedicated object-type adversary
(`make verify-citations`). In its first application the protocol failed one of the seven
retroactive cards this repository itself wrote (an estimator labeled as an algorithm);
the card was corrected and re-adjudicated. A citation without a passing card is an orphan
claim and halts the pipeline.

**M1 prior, parameterized and then flipped.** The v0.1.0 rule "nothing passes round 1"
became the configuration parameter `m1.round1_auto_fail` (Workstream E), was ablated in
the calibration study, and — on the basis of the results — its default is now `false`.
Per L5, the flipped default is informed by the study but not validated by it.

## 5. The calibration study (v0.2.0)

**Design.** Twenty theses were seeded in contexts sharing no state with any evaluator:
ten known-flawed (15 planted flaws across six classes: leakage, uncorrected multiple
testing, false novelty, citation misuse, irreproducibility, circular design) and ten
known-sound reproduction-grade proposals on public, openly licensed data. Labels were
sealed by SHA-256 commitment before any run and held outside the repository tree during
evaluation; filenames were salted and shuffled; a mechanical leakage grep gated the
corpus. Each of the 40 evaluations (20 theses × two M1 arms) ran in a fresh evaluator
context through six gates. Metrics, the attribution rule (correct reason requires flaw
class AND locator match), the analysis script, the stopping rule, and a 25M-token budget
cap were frozen at tag `calibration-prereg-v1` before any run. The study completed with
zero protocol exclusions; one reporting deviation is logged (`calibration/DEVIATIONS.md`,
DEV-1: a checkpoint presentation said "16 plants" where the binding allocation matrix,
the seeded corpus, and the tagged registration consistently say 15 — a designer
arithmetic error corrected before the tag, with no effect on any denominator).

**Results.** Full tables: `calibration/RESULTS.md`; headline table: `README.md`. Both
arms killed 10/10 flawed theses and missed 0/15 plants entirely; correct-reason
attribution was 13/15 (M1-ON) and 14/15 (M1-OFF). The arms separate on the sound arm:
under the round-1 auto-fail prior, 8/10 known-sound theses were killed and pooled
validity specificity was 0.72 [0.58, 0.84]; without it, 1/10 and 0.96 [0.86, 1.00] — with
no observed sensitivity benefit to the prior. A uniformly rejecting filter predicts near-zero specificity
with sound-arm kill rates near one; the data are inconsistent with that in both arms —
in M1-OFF (specificity 0.96 [0.86, 1.00], 1/10 sound killed), and under M1-ON
through attribution (13/15 correct-reason) and specificity 0.72 [0.58, 0.84], well above
the near-zero a uniform filter predicts.

**Scope of inference.** The study licenses exactly this and no more: the prior inflates
false positives on a seeded corpus, and the v0.1.0 run operated under that prior. The
five v0.1.0 abandonments were separately upheld by the corrected re-read on correctly
read sources and remain upheld (L6); no reader should infer they were artifacts of the
prior. Weak cells in the measurement are named in L3; the same-family and small-n bounds
are L2 and L1.

## 6. The general problem this instantiates

An evaluation system that rejects candidates cannot be distinguished, from its rejections
alone, between discriminating and indiscriminate behavior; the distinction requires a
controlled, pre-registered study on inputs with known ground truth, blinded from the
evaluator, with attribution — not just verdicts — as the scored quantity. That is the
general problem of which this repository's v0.1.0 record was an instance, and v0.2.0
performs exactly that study (`calibration/RESULTS.md`). The methodological lineage is the
deflation literature in quantitative finance: Bailey and López de Prado's probability of
backtest overfitting and deflated Sharpe ratio, and Harvey, Liu and Zhu's
multiple-testing corrections for discovered factors, all of which price the selection
step an evaluator performs over many candidates; the calibration study transports that
discipline to the evaluator itself, asking whether the selector's own error rates are
known. (Lineage citations are context, not load-bearing claims; per the CFP they receive
citation cards before any manuscript submission.)

## Anonymization

Domain-only. No employer, firm, division, geography, private-system name, private-dataset
name, or author-fingerprint token appears in this document or the study artifacts; all
corpus materials derive from public, openly licensed sources.
