# Provenance — The integrity HALT and retraction (Limitation W4)

**This is the flagship failure of the run, and it is shipped as a failure.**

The simulation that was meant to be the showpiece of the system catching its own error —
the "self-policing" exhibit — **itself failed the system's own reproducibility verifier.**
The proof-of-self-policing did not survive self-policing.

## What was retracted

The WF-2 simulation headline: *"contrast collapse — the lead is undefined at realistic scale."*

## Why it was retracted

1. **Provenance contradiction (the verifier would fail it).** The committed, frozen reference
   for the reproduce gate and the reproduced run transcript **disagree on core parameters**:
   - committed reference: Monte-Carlo replications = 400, critical statistic ≈ 0.007291,
     anchor labelled "contrast-collapse", point estimate = null;
   - reproduced transcript: Monte-Carlo replications = 800, critical statistic ≈ 0.00467,
     anchor labelled "selection-degenerate".
   The verification script would **FAIL** the transcript against the committed reference on both
   the replication count and the critical statistic. The headline was therefore **never
   reproduce-verified.**
2. **Tautological setup (the result was hard-wired).** An adversary showed the "collapse" was
   forced by the data-generating process itself (the top group was pinned into a single cluster,
   same-cluster correlation forced to its maximum, the contrast-variance forced below threshold
   on every draw, and one grid point excluded). The collapse was built in, not discovered.

## Status and handling

- **RETRACTED / UNVERIFIED.** The headline must **not** be cited or carried forward as a finding.
- The underlying winner's-curse line was independently killed on novelty grounds (see `wf3.md`),
  so nothing downstream depends on this simulation.
- The simulation source and the four figures it produced are **retained only as provenance** of a
  killed line, clearly labelled, and are **excluded from every reproducibility claim**
  (see `../MANIFEST.md`, `../REPRODUCIBILITY.md`).

## Why this is in the release at all

Because hiding it would be the dishonest move. The system's design claim is that it can HALT on
its own integrity failures. The most honest evidence available is that when its own showpiece
self-policing exhibit failed the integrity check, it was HALTed and retracted rather than shipped.
That is the only sense in which "self-policing" is demonstrated here — and it is demonstrated by a
**failure**, with no positive result attached, on **n = 1**.

## Anonymization

Domain-only. The simulation is a synthetic-only construction; it contains and references no
private data. Author-fingerprinting tokens from the source artifacts (absolute home-directory
paths) were removed from this summary. No employer, firm, geography, private-system, dataset, or
ticker identifier appears.
