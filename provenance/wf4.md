# Provenance — WF-4 (Fresh-domain M4 gate)

**Phase:** P0/P2 novelty collision check (M4), fresh domain.
**Candidate under test:** an agent-benchmark temporal-validation transfer — applying
temporal / walk-forward (expanding-window) validation to agent benchmarks.

## Verdict trail

- **decision: FAIL.**
- Adversarial self-play: **3 rounds used**; **red-team final: REJECT.**
- Supporting review rated **MAJOR**; a component check **PASS**.

## Why it was killed (K4)

A recent prior work already runs the temporal expanding-window protocol on an agent benchmark
(reporting a high rank correlation with rank-stable / score-fragile behavior). The signature
"two-keyed purge" was shown to be degenerate on a widely used verified benchmark (the
overwhelming majority of items fall before the cutoff), and the out-of-sample window was
confounded by contamination and scaffold non-stationarity. The transfer was pre-occupied.

## Adversary

- Red-team adversary ran the full 3-round cap and returned **REJECT**; the kill stands on the
  collision plus the degeneracy/confound findings.

## Outcome

Candidate **abandoned (K4)**. Note: the citation underpinning this kill was later confirmed
**sound** in the WF-6 audit (the second of the two kills whose original citation held up).

## Anonymization

Domain-only. Described generically as an agent-benchmark temporal-validation transfer. No
employer, firm, geography, private-system, dataset, or ticker identifier appears.
