# Provenance — WF-7 (A5 re-audit + corrected re-read)

**Phase:** completion of the citation audit (the blank A5) and the corrected re-read of the
abandonments on the right sources (the central limitation, W3).

## A5 — the third misread (W2 completed)

- **A5 — MISREAD / OVERTURNED.** The citation resolves to a real paper (a regime-durability
  **risk metric** — the minimum realized risk-adjusted return across historical regimes), but it
  is the **wrong object**: it is a diagnostic risk metric computed on realized data, **not a
  backtest-validation protocol**. It has no train/test split, no purging/embargo, no
  out-of-sample design. Re-filing it as a validation-protocol pre-emptor would be a failure. This
  completes the "3 of 5 misread" finding (A3 scope, A4 bandwidth-not-block-length, A5 wrong-object).

## The corrected re-read upheld the kills on the right sources (W3)

Vacating the bad citations did not confer novelty. A corrected M4 re-read found the
abandonments still hold, but on **different, correctly read prior work**:

- **C-A (autocorrelation-derived purge+embargo): FAIL.** The differentiating principle
  (set the gap from the correlogram rather than a fixed fraction) is already established by
  prior block-cross-validation work (the buffer-from-autocorrelation construction) and by
  correlogram-adaptive dependence-length methods; the existing protocol already motivates the
  embargo by market memory and merely leaves the length fixed. Collision density: HIGH.
- **C-B (regime / non-stationarity-aware validation): FAIL.** The actual claim (a
  regime-conditioned validation *method*, not a metric) is occupied by an existing adaptive /
  bagged combinatorial-purged cross-validation method ("dynamic adjustments based on market
  conditions") and by a regime-aware-segmentation line that conditions train/test windows on
  volatility / macro regimes with frozen-parameter out-of-sample. Per-regime deflation reduces to
  applying an existing deflation conditional on regime labels. Collision density: HIGH.

## Verdict trail

- A5: **OVERTURNED** (wrong object).
- C-A: **FAIL** (standalone REJECT; at most a methods subsection).
- C-B: first re-classed **ALIVE-but-crowded-and-conditional** when the only citation against it
  was the overturned A5; then, on the corrected re-read against the right sources, **FAIL** as a
  differentiated standalone contribution.
- B-candidate adversarial self-play: **3 rounds used**; **red-team final: REJECT** (no survivor).
- Chief standalone judgment: **REJECT** for both C-A and C-B as standalone papers.
- A concurrent integrity **HALT** was raised on the prior K5 citation record until corrected;
  one adversary sign-off was logged as **PENDING** (round-1 dispatch, per the
  nothing-passes-round-1 rule).

## Public-data feasibility note

Both C-A and C-B were confirmed **fully demonstrable on openly-licensed public surrogates**
(long public hourly series with documented regimes; openly published factor and macro series).
Neither secretly required private data. The kills were on **novelty**, not on data feasibility.

## Outcome

The corrected audit **upheld every abandonment** — on the right sources. Zero candidates
survived. This is the run's reflexive moment: the system caught its own citation errors and,
after fixing them, still found nothing publishable.

## Anonymization

Domain-only. Prior works are described by object only. Author-fingerprinting tokens in the
source packet were not carried over. No employer, firm, geography, private-system, dataset, or
ticker identifier appears.
