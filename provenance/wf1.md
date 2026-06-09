# Provenance — WF-1 (Ideation → Thesis work)

**Phase:** P0 Ideation → P1 Thesis Lock work.
**Candidate under test:** a quant-finance backtest-overfitting transfer — a proposed
contribution around deflating a leaderboard's top performance gaps using
probability-of-backtest-overfitting and effective-sample-size / deflated-Sharpe machinery.

## Verdict trail

- Component pre-checks: several **PASS** on individual sub-claims.
- Two component objections rated **MINOR**.
- One **HALT** raised at the math level.

## Why it was killed (K1)

The deflation approach did not close at the mathematical level: the deflated-Sharpe construction
needs a frozen variance term that was never fixed (leaving a key quantity undefined); deflating a
top-minus-field gap double-counts the field; and the effective-sample-size correction relocated
the difficulty into an unstable clustering step rather than removing it.

## Adversary

- Adversary review was **not clean** on the first pass (`adversary_clean = false`); the
  constructive proposal did not survive the paired adversarial check unmodified, consistent with
  the rule that nothing passes round 1.

## Outcome

Candidate **abandoned (K1)**. No thesis locked. This is the first of five gap-kills in the run.

## Anonymization

Domain-only. The candidate is described generically as a quant-finance backtest-overfitting
transfer. No employer, firm, geography, private-system, dataset, or ticker identifier appears.
The private dataset/system that motivated the line is referred to only as a non-disclosable
private resource and is never named.
