# Case Study — A Rigor-Gated Research Organization That Abandoned Everything It Tried

*Limitations-forward. Read the limitations before the description; they are the point.*

## 1. What this is, in one honest sentence

**The strongest objection leads (W5):** at n = 1, a gate that rejects 5/5 candidates is
observationally indistinguishable from a uniformly-rejecting filter (or from a correctly-discerning
one); nothing here rules out that the gates simply reject everything. Separating discernment from
indiscriminate rejection would require a controlled multi-run study with known-good and known-bad
inputs, which was not done.

With that caveat first: this is the account of a single documented end-to-end run of a
domain-agnostic, rigor-gated multi-agent research organization in which the system generated
candidate research theses and **abandoned every one of them** (0 of 5 survived), retracted its own
flagship integrity exhibit, and produced citation work in which **three of five kills were later
found to rest on misread citations.** The **same system** produced both the misreads and the audit
that surfaced them, so this is **not** a self-catch to be credited; it is a citation defect a later
pass happened to surface. Reaching the three-of-five count required **two audit passes** — one
citation was blank/unadjudicated on pass 1 and surfaced only on pass 2 — so the audit was less
competent than a single-pass framing would imply. What remains is a reusable software artifact and
this warts-first record rather than any positive research result. The system emitted reject and
halt outputs on its own work; whether any of those outputs was correct is not established by this
single run.

## 2. Limitations first (these come before everything else)

Nothing in the rest of this document should be read except through these three limitations. They
are not caveats appended to a result; there is no result, and these limitations are the substance.

- **L1 — This is n = 1; a record of outputs produced on one run, not a controlled study.** One
  run was documented. The most it can establish is that the system *produced* reject and halt
  outputs on its own work; it does **not** establish that any of those outputs was correct, how
  often the gates fire, how often they should, or whether they fire correctly in general. There is
  no kill rate, no fraction, no "how often," and no demonstration that the machinery works — a
  uniformly-rejecting filter would produce the same outputs (see Section 5). Any rate or
  correctness claim would require a controlled, pre-registered, multi-run study, which was not
  performed.
  (Source: `provenance/wf6.md` — the n = 1 reasoning audit explicitly blocked all rate/fraction
  language and any "fully avoids self-certification" claim; `provenance/closeout.md` tally;
  `README.md`, "What this is NOT".)
- **L2 — The flagship integrity exhibit failed its own verifier and is retracted.** The one
  simulation meant to showcase the system catching its own error itself failed the system's
  reproducibility check: the committed frozen reference and the reproduced transcript disagree on
  core run parameters (committed: 400 Monte-Carlo replications, critical statistic ≈ 0.007291;
  reproduced: 800 replications, critical statistic ≈ 0.00467), and an adversary showed the
  "collapse" was hard-wired by a tautological data-generating process. The headline was therefore
  never reproduce-verified. It ships **RETRACTED / provenance-only**, never as evidence.
  (Source: `provenance/integrity_halt_retraction.md`; `provenance/wf2.md`; `MANIFEST.md` RETRACTED
  block.)
- **L3 — Citation work was wrong on three of five abandonment-citations, and reaching that count
  itself took two audit passes.** A scheduled audit gate re-fetched and re-read at primary source
  the five citations underpinning the abandonments. The **first** pass flagged two misreads — a
  scope overclaim (a transferability bound that holds only within the convex hull of source
  domains, used as if it were an unrestricted target guarantee) and an object error (a smoothing
  bandwidth mistaken for a block length) — and left a third citation blank / not adjudicated. The
  third misread — a wrong-object error (a regime-durability risk *metric* cited as if it were a
  backtest-validation *protocol*) — surfaced only on a **second** audit pass. So the full
  three-of-five count was not a single first-pass result; the audit itself needed two rounds to
  reach it. The original reasoning behind the kills was, in part, defective. The downstream gate
  flagged the errors, but the originating fact is the misreads themselves (three of the five, on
  this one run — not a rate), not the flag — and the gate and the error came from the same system.
  (Source: `provenance/wf6.md` — first pass: A3 scope and A4 bandwidth misreads, A5 blank on this
  pass; `provenance/wf7.md` — second pass: A5 wrong-object misread; `MANIFEST.md` line 30,
  "A5 blank-then-wrong-object".)

A fourth, framing-level limitation governs all three: this release deliberately makes **no claim
that the system "works."** A system reporting favorably on its own rigor is exactly the
self-certification failure the operating standard forbids; the most this document can honestly
say is documented in Section 6. (Source: `README.md`, "What this is NOT"; `MANIFEST.md`, last
row.)

## 3. What the artifact is (the part that is actually reusable)

Setting the run aside, the retained, reusable object is a **domain-agnostic, rigor-gated
multi-agent research organization**: a set of role-played specialist agents plus an orchestration
spec, designed to drive a research lifecycle (ideation → thesis lock → literature →
methodology/pre-registration → execution → drafting → review → production → submission package)
under explicit, executable quality gates. Concretely:

- **38 specialist role definitions** (in the source tree's `.claude/agents/`), each carrying an
  executable pass/fail gate, a named-failure-mode list, a designated adversary, and authority to
  HALT the pipeline.
- **1 orchestrator role** (the operating manual in the source tree's `CLAUDE.md`), which routes
  work through the phases, enforces the handoff topology, and stops at human checkpoints.
- A **God-Tier Operating Standard (GTOS)** inherited by every role: (1) every gate is an
  executable script or unambiguous yes/no; (2) every role keeps a named-failure-mode list;
  (3) self-verification before handoff; (4) calibration discipline — every claim tagged
  `proof | empirical | analogical | speculative`, confidence never exceeding tier;
  (5) adversarial pairing, so nothing certifies itself; (6) provenance, so orphan claims HALT;
  (7) kill authority.
- **Six mechanisms (M1–M6):** M1 adversarial self-play (capped at 3 rounds, nothing passes round
  1); M2 a pre-registration freeze; M3 a reproduce-from-scratch gate; M4 a novelty collision
  check; M5 a paper-level calibration scorecard; M6 per-phase kill criteria.

(Source: `README.md`, "What this is"; `REPRODUCIBILITY.md`, "What is in scope";
`provenance/closeout.md`, "What was retained as reusable".)

## 4. The documented run as a case study (five kills + one vehicle pivot)

Across this one run the organization opened five candidate research lines and killed each, then
downgraded the publication vehicle. Generically, one line each:

- **K1 — quant-finance backtest-overfitting transfer.** A deflation contribution (probability of
  backtest overfitting / effective-sample-size deflation) that did not close at the mathematical
  level — an undefined frozen-variance term, a double-counted field, and difficulty relocated into
  an unstable clustering step. Killed at the math level. (Source: `provenance/wf1.md`.)
- **K2 — post-selection-inference / "inference on winners" framing.** A pivot whose supporting
  simulation was retracted on integrity (see L2) and whose magnitude framing was dead. Abandoned.
  (Source: `provenance/wf2.md`; `provenance/integrity_halt_retraction.md`.)
- **K3 — winner's-curse collision.** A winner's-curse / post-selection-inference contribution that
  collided with established valid-inference-for-the-winner and rank-confidence-set work; three
  adversarial rounds, red-team REJECT. (Source: `provenance/wf3.md`.)
- **K4 — agent-benchmark temporal-validation transfer.** Pre-occupied by an existing temporal
  expanding-window protocol, with the proposed purge shown degenerate and the out-of-sample
  window confounded; three adversarial rounds, red-team REJECT. (Source: `provenance/wf4.md`.)
- **K5 — time-series data-advantage line.** A finance / time-series validation contribution whose
  every method component was already owned by prior work, leaving the private data itself as the
  only unique element — which can never be published or third-party reproduced; kill criteria
  frozen up front, red-team REJECT. (Source: `provenance/wf5.md`.)
- **Vehicle pivot.** With no surviving thesis, the M4 vehicle decision downgraded the output from a
  standalone methods/empirical paper to an **OSS release plus this abandoned-project case study**,
  because there was no differentiated, non-self-certifying, evidence-sufficient standalone claim.
  (Source: `provenance/wf6.md`, "vehicle M4 decision: SECTION-OSS-ONLY".)

The structural diagnosis the run surfaced, offered as a reusable ideation filter and **not** as a
validated finding: **reproducible = non-novel; novel = non-reproducible.** The attempt to convert
a private-data/system advantage into a public methods contribution under a non-disclosure
constraint is blocked simultaneously by three independent walls — novelty (the methods are all
known), reproducibility (a reproduce-from-scratch gate needs public data), and non-disclosure
(the private resource can never be published). (Source: `provenance/closeout.md`, "structural
diagnosis"; `provenance/wf5.md`.)

## 5. The citation-audit gate (a scheduled gate flagged three of five misreads, over two passes)

The honest, deflationary reading of this section comes first: the system's citation work was
**wrong on three of five citations**, and reaching that full count took **two audit passes** — the
first flagged two misreads and left a third citation unadjudicated; the third misread surfaced only
on a second pass. The errors were surfaced not by any act of discretion but by a **scheduled,
mechanical P6-style citation-audit gate** that re-fetches and re-reads every abandonment-citation
at primary source regardless of confidence. The same machinery that produced the misreads also ran
the gate that flagged them; there is no separate, virtuous "self-catch" to credit, and the audit's
own need for a second pass is itself a wart, not a strength. The load-bearing fact is the error,
not the recovery.

- **A scheduled audit gate flagged the misreads across two passes (W2).** The gate re-read all
  five abandonment-citations at primary source. On the **first** pass, two held up (the
  winner's-curse collision and the agent-benchmark temporal-validation collision were CONFIRMED /
  SOUND), two were misread — A3 a convex-hull scope overclaim and A4 a bandwidth mistaken for a
  block length — and one, A5, was left **blank / not adjudicated**. A5 was the third misread (a
  risk metric mistaken for a validation protocol), but it surfaced only on a **second** pass, so
  the full three-of-five count was reached over two rounds, not one. On the first pass the
  integrity sign-off already raised a **HALT** (two confirmed misreads plus one blank failed the
  "all five sound" precondition): the evidentiary basis for the kill set, as originally cited, did
  not hold, and the affected gaps were declared reopened pending correction. This is an error-prone
  process, itself needing two passes, partially corrected by a downstream gate — not a system that
  polices itself by intent.
  (Source: `provenance/wf6.md`, "P6-style adversarial citation audit" — A3, A4 misread, A5 blank on
  this pass; `provenance/wf7.md` — A5 wrong-object misread on the second pass.)
- **A corrected re-read upheld the kills on the right sources (W3).** Vacating the bad citations
  did not confer novelty. Re-read against the correct prior work, the abandonments still held:
  the autocorrelation-derived purge+embargo line (C-A) collided with established
  buffer-from-autocorrelation block-cross-validation and correlogram-adaptive dependence-length
  methods; the regime/non-stationarity-aware validation line (C-B) collided with an existing
  adaptive/bagged combinatorial-purged cross-validation method and a regime-aware-segmentation
  line. Both FAIL as differentiated standalone contributions. (Source: `provenance/wf7.md`,
  C-A / C-B.)
- **Both corrected lines were confirmed feasible on public data.** Neither C-A nor C-B secretly
  required private data; both are fully demonstrable on openly-licensed public surrogates. The
  kills were on **novelty**, not on data feasibility — which is why correcting the citations did
  not resurrect them. (Source: `provenance/wf7.md`, "Public-data feasibility note".)

**The strongest objection against this artifact, stated plainly.** The only documented run ended
in 0 of 5 survivors — total abandonment. A gate set that rejects everything is, on this evidence,
observationally indistinguishable from a gate set that is correct: a filter that fails every input
scores identically to one that discriminates. Nothing here shows the gates fire *correctly* or
*discriminatingly*; the run shows only that the system *emitted* reject and halt outputs, which is
exactly what a uniformly-rejecting filter would also do. "The gate caught the misreads" is not
independent corroboration either, because the same system generated both the misreads and the gate,
the full misread count took two passes to reach, and on n = 1 the catch is one event, not a rate.
The claim that the conclusions "survived the correction" is similarly weak: the conclusion that
survived is itself a universal rejection, so its survival adds no discriminating evidence. The
honest shape of this section is therefore citation work wrong on 3 of 5 (reached over two audit
passes), a downstream gate that flagged the errors, and a corrected re-read that again rejected
everything — with no demonstration, in any direction, that the gates are calibrated or that the
machinery works.

## 6. Honest takeaway

What ships is narrow and on purpose: **a reproducible software artifact plus an honest account of
a system that deflated its own narrative.** The retained artifact — the role definitions, the
orchestration spec, the operating standard, the mechanisms, and the full anonymized audit trail —
is reusable as-is; the run that exercised it produced five kills, one retraction, one vehicle
downgrade, and zero survivors. (Source: `provenance/closeout.md`, tally and "What was retained".)

This document explicitly does **not** claim that the system "works," and it does not claim the
weaker proposition that the system reliably polices itself. The single most honest piece of
evidence available is a failure: when the run's flagship integrity exhibit failed the
reproduce-from-scratch check, a gate produced a HALT/retraction output rather than shipping the
exhibit. That a halt output was emitted on a bad input does not establish that the output was the
generally correct response, that the gates fire correctly in general, or that the machinery works;
on n = 1 it is one event, not a rate. Stripped of any virtue framing, the evidence is that the
system emitted reject/halt outputs and abandoned everything — outputs a uniformly-rejecting filter
would produce identically (the strongest objection, argued in full in Section 5). (Source:
`provenance/integrity_halt_retraction.md`, "Why this is in the release at all"; `README.md`, "What
this is NOT".)

Two caveats travel with that artifact and are not separable from it. First and strongest (W5): the
unresolved possibility that the gates merely reject everything — at n = 1 a gate that rejects 5/5
candidates is observationally indistinguishable from a uniformly-rejecting filter, and nothing here
rules that out (Section 5). Second: three of five kills were later found to rest on misread
citations — surfaced by the same system that produced them, so not a self-catch to be credited, and
reaching that count required two audit passes (one citation was blank/unadjudicated on pass 1,
surfacing only on pass 2), so the audit was less competent than a single-pass framing would imply
(Section 5). Neither is an assertion that rigor was achieved or that the system works. (Source:
`README.md`, "The credible contribution".)

---

### Anonymization

Domain-only. No employer, firm, division, geography, private-system name, private-dataset name,
venue, or ticker identifier appears. The private resource that motivated and ultimately blocked
the abandoned research is referred to only generically (a non-disclosable private multi-decade,
high-frequency, cross-asset dataset and validated backtest/execution system) and is never named.
The maximum permitted self-reference, *"engineer in a regulated industrial sector,"* is not
invoked as a claim. Author-fingerprinting tokens (absolute home-directory paths, the author
username, and personal email addresses) do not appear. (Anonymization basis: every cited
`provenance/*.md` "Anonymization" footer; `REPRODUCIBILITY.md`, "Anonymization gate".)
