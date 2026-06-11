# Provenance — WF-6 (Citation audit + vehicle M4)

**Phase:** P6-style adversarial citation audit of the five abandonment-citations, plus the M4
gate on the publication vehicle.

## What the audit found (the central limitation, W2)

Five citations underpinning the abandonments were re-fetched and re-read at primary source.
**Three of five were misread:**

- **A1 — CONFIRMED / SOUND.** The winner's-curse collision citation held up (the load-bearing
  claims matched the source). Kill stands. (Two citation-hygiene caveats were logged: an
  unverified locator number and a selective-metric framing, neither fatal.)
- **A2 — CONFIRMED / SOUND.** The agent-benchmark temporal-validation collision citation held up.
  Kill stands. (One minor figure-conflation note.)
- **A3 — MISREAD (scope overclaim).** The cited domain-generalization transferability bound is
  **restricted to the convex hull of source domains**; the kill had used it as if it were an
  unrestricted target guarantee. Author was also miscited (first author was wrong). Kill
  soundness: SUSPECT.
- **A4 — MISREAD (object error).** The cited block-length-selection work owns a **smoothing
  bandwidth**, not a block length; the autocorrelation cutoff is an intermediate bandwidth, and
  the deliverable is a closed-form spectral functional, not the autocorrelation lag directly.
  The kill claimed object-identity that does not hold. Kill soundness: SUSPECT / premature.
- **A5 — BLANK on this pass.** Not adjudicated; re-audited in WF-7.

## Verdict trail

- Overclaim sweep: **REJECT** (the conjunctive "all five sound" precondition fails: two misreads
  plus one blank).
- Integrity sign-off (last authority): **HALT** — the evidentiary basis for the kill set, as
  originally cited, does not hold. The gaps killed by the defective citations were declared
  reopened pending correction.
- The vehicle M4 decision: **SECTION-OSS-ONLY** — there is no differentiated, non-self-certifying,
  evidence-sufficient standalone-paper claim; the maximal defensible artifact is an OSS release
  plus an honest abandoned-project case study. The nearest-comparator judgment was a
  conditional / re-classified accept-as-case-study, not a standalone main-track paper.
- The n=1 reasoning audit explicitly **blocked** any "rate / fraction / how often" language and
  any "fully avoids self-certification" claim; n=1 supports an existence demonstration only.

## Adversary

- The audit is itself the adversarial product; the red-team final on the vehicle was **REJECT**
  for a standalone paper (no manuscript exists; the headline is an abandoned-project post-mortem;
  the denominator is degenerate; the flagship exhibit is provenance-broken; self-certification is
  not discharged at reader level). These FATALs are what drive the OSS-release-only vehicle.

## Outcome

Citation basis **compromised as originally cited**; kills sent for corrected re-read (WF-7).
Vehicle fixed to **OSS release + case study**. A concurrent integrity HALT stood on the retracted
simulation exhibit.

## Anonymization

Domain-only. Cited prior works are described by their object (a transferability bound; a
block-length / bandwidth selector; a winner's-curse correction; an agent-benchmark temporal
protocol), not in a way that identifies any author of this release. No employer, firm, geography,
private-system, dataset, or ticker identifier appears.
