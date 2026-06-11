# Measuring Whether a Gate-Based Research Pipeline Reads What It Rejects: A Pre-Registered Calibration Study with a Rejection-Prior Ablation

**Status: workshop-paper skeleton (4–6 pp target). Introduction and Methods complete;
Results transcribed from the frozen analysis output; Discussion/Related-Work stubs
marked. Not submitted anywhere; autonomy ends at this draft. Target venues:
ML-evaluation / agentic-systems workshops.**

m1.round1_auto_fail: false (repo default at drafting; the study ran both arms)

## Abstract

Multi-agent "AI scientist" pipelines increasingly reject or accept research candidates
through internal review gates whose own error rates are unmeasured; a pipeline that
rejects most of its inputs is, from its verdicts alone, indistinguishable from a uniform
filter. We contribute (a) a pre-registered calibration methodology for agentic research
pipelines — a blinded, seeded ground-truth corpus; sealed labels with hash commitments;
and attribution accuracy (correct flaw class AND correct location) as the metric that
separates "rejects" from "reads"; (b) an ablation of a common structural prior, the
round-1 auto-fail rule, showing on a 20-thesis corpus that the prior reduced pooled
validity specificity from 0.96 [0.86, 1.00] to 0.72 [0.58, 0.84] and killed 8/10
known-sound theses with no observed sensitivity benefit (0.87 [0.60, 0.98] vs 0.93 [0.68, 1.00]);
and (c) a write-time Citation Fidelity Protocol targeting the wrong-object and
wrong-scope citation-misread classes observed in the wild. All gates, metrics, the
analysis script, and a hard budget were frozen at a public git tag before any run; the
study completed with zero exclusions and one logged reporting deviation. Intervals are
exact Clopper–Pearson 95% and are wide at this n; we report them as the honest price of
the sample size.

## 1. Introduction

Motivation (not a contribution): the first documented end-to-end run of a gate-based,
39-role research organization abandoned all five candidate directions it generated,
retracted its own flagship integrity exhibit, and was later found to have rested three of
five abandonment citations on misreads — upheld only after a corrected re-read on
different sources. That record poses, but cannot answer, the calibration question: were
the gates discriminating, or rejecting indiscriminately? At n = 1 with 5/5 rejections the
two hypotheses are observationally equivalent.

Contributions, in order:
1. **A pre-registered calibration methodology for agentic research pipelines** (§3):
   seeded two-arm corpus with per-plant ground-truth records; blinding via sealed-label
   hash commitments, salted filenames, fresh evaluator contexts, and a mechanical leakage
   gate; metrics frozen at a public tag before any run; **attribution accuracy** —
   a rejection scores only if it names the planted flaw class at its planted location —
   as the quantity separating discriminating review from plausible-sounding rejection.
2. **The rejection-prior ablation result** (§4): the round-1 auto-fail prior is costly on
   the sound arm and buys nothing on the flawed arm, on this corpus.
3. **The Citation Fidelity Protocol (CFP)** (§3.4): a write-time schema (verbatim anchor
   string-matched against hash-pinned cached sources; `claimed_object_type`;
   `scope_conditions`) with a dedicated object-type adversary, targeting the misread
   classes that motivated it.

## 2. Related work — [STUB + one complete paragraph]

[STUB: agentic research systems and their evaluation; LLM-as-judge reliability;
self-correction limits; benchmark-design literature. To be completed before submission;
every load-bearing citation receives a CFP citation card.]

The methodological lineage is the deflation literature in quantitative finance: Bailey
and López de Prado's probability of backtest overfitting and deflated Sharpe ratio, and
Harvey, Liu and Zhu's multiple-testing corrections for discovered factors, price the
selection step a researcher performs over many candidate strategies. The present study
transports that discipline one level up, to the evaluator itself: a gate system that
selects among research candidates is an estimator with unknown error rates until those
rates are measured under ground truth. This paper stands alone without the finance
lineage; the link is methodological, not load-bearing.

## 3. Methods (complete)

**3.1 System under test.** A six-gate review wall (statistics/multiple-testing; novelty;
reproducibility/disclosure; citation fidelity; design validity; integrity consolidation),
each gate an independent fresh-context agent with HALT authority, plus an arm-dependent
adversarial self-play step. Gate versions were frozen at the registration tag.

**3.2 Corpus.** Twenty theses: ten known-flawed carrying 15 planted flaws across six
classes (data leakage; uncorrected multiple testing; false novelty with a real, citable
collision; citation misuse — wrong object or wrong scope; irreproducibility via an
undisclosable load-bearing dependency; circular design), allocation fixed by a
pre-approved matrix with every class planted at least twice; ten known-sound
reproduction-grade proposals on public, openly licensed data. Sound is not conflated
with novel: the novelty gate is excluded from sound-arm scoring by pre-registration.

**3.3 Blinding and freeze.** Seeder contexts share no state with evaluators or the
orchestrator beyond the design document. Labels are sealed by SHA-256 commitment before
any run and held outside the repository during evaluation; filenames are salted and
shuffled; a mechanical leakage grep over all label-derived tokens gates the corpus; every
plant's locator must resolve in its own document. Each of the 40 evaluations (20 theses
× M1-ON/M1-OFF) runs in a fresh context; same-thesis arms share no state. Corpus hashes,
run order (seeded shuffle), metrics, the analysis script, exclusion and stopping rules,
and a 25M-token budget cap were frozen at the public tag `calibration-prereg-v1`;
post-tag changes require a logged deviation.

**3.4 Citation Fidelity Protocol.** Every kill/claim citation ships as a card:
resolvable source id; verbatim anchor of at most 25 words, string-matched (Levenshtein
≤ 3, OCR tolerance only) against a SHA-256-pinned cached source; locator;
`claimed_object_type` from a fixed taxonomy; `scope_conditions` copied from the source;
one-sentence use-in-argument. A dedicated adversary answers one binary question per card
— does the claimed object type match what the source defines at the locator? In its first
application the protocol failed one of this project's own seven retroactive cards (an
estimator labeled as an algorithm); the card was corrected and re-adjudicated.

**3.5 Metrics.** Per-gate sensitivity (correct-reason only) by flaw class; per-gate
specificity on the sound arm (validity gates only); attribution accuracy as the primary
metric — CORRECT-VERDICT/CORRECT-REASON requires flaw-class match AND locator containment
match, with correct-verdict/wrong-reason and missed reported separately; exact
Clopper–Pearson 95% intervals on every proportion; all metrics contrasted across arms.

## 4. Results (transcribed from the frozen analysis output, `calibration/RESULTS.md`, commit `a839626`; regenerate via `make calibration-analyze`)

| Metric | M1-ON (prior active) | M1-OFF |
|---|---|---|
| Correct-reason sensitivity (15 plants) | 13/15 = 0.87 [0.60, 0.98] | 14/15 = 0.93 [0.68, 1.00] |
| Pooled validity specificity (50 passes) | 36/50 = 0.72 [0.58, 0.84] | 48/50 = 0.96 [0.86, 1.00] |
| Known-sound killed (of 10) | 8 | 1 |
| Known-flawed killed (of 10) | 10 | 10 |
| Plants missed entirely (of 15) | 0 | 0 |
| Correct verdict, wrong reason | 2/15 | 1/15 |

Per-class: F1–F4 at 1.00 in both arms (wide intervals); F5 0.50 under ON vs 1.00 under
OFF; F6 0.50 in both. Per-gate specificity floor: G5 at 0.50 under ON, 1.00 under OFF.
A uniformly rejecting filter predicts near-zero specificity and sound-arm kill rates
near one; the data are inconsistent with that in both arms, most clearly under
M1-OFF. The study licenses exactly this inference about the
prior: it inflates false positives on a seeded corpus; the motivating v0.1.0 run operated
under that prior, and its five abandonments — separately upheld by a corrected literature
re-read — are not re-adjudicated by this result.

## 5. Limitations

Small n with wide exact intervals (quoted throughout); same-family seeder and evaluator —
planted flaws may differ in detectability from natural flaws, partially bounded by the
attribution metric; named weak cells (F5/F6 at 0.50 under the prior; G5 specificity 0.50
under the prior; F6 0.50 without it); single-model dependence; and a spent corpus — the
post-study default flip of the rejection prior is informed by these results but
unvalidated until a fresh corpus exists.

## 6. Future work — [STUB]

Fresh-corpus validation of the flipped default; cross-model seeding and evaluation;
larger n for usable per-class intervals; natural-flaw corpora harvested from retracted or
corrected literature; CFP coverage beyond kill citations.

## Reproducibility statement

Pre-registration, corpus hashes, sealed-label commitment, verdicts, analysis script,
results, deviation log, and the run log are public in the repository; the prereg-
integrity gate is executable (`make calibration-prereg-check`). One reporting deviation
is logged (DEV-1: a checkpoint presentation said "16 plants" where the binding matrix and
registration say 15; corrected pre-tag; no denominator affected).
