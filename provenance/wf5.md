# Provenance — WF-5 (Time-series data-advantage M4 gate)

**Phase:** P0/P2 novelty collision check (M4), with the kill criteria frozen up front.
**Candidate under test:** a finance / time-series validation contribution leveraging a private
data advantage — recalibrating combinatorial-purged cross-validation, probability-of-
backtest-overfitting, and deflated-Sharpe machinery, plus regime-aware validation and a
transfer-of-validity audit.

## Frozen gate

- The M4 kill criteria for this re-scoped domain were **frozen before** any nearest-prior-work
  was read (recorded by the program-manager), to block motivated reasoning. The frozen rule:
  any one occupying prior work ⇒ REJECT.

## Verdict trail

- **FAIL-RECONSIDER** at the workflow level.
- Adversarial self-play: **3 rounds used**; **red-team final: REJECT.**
- Supporting reviews rated **MINOR** / **MAJOR**.

## Why it was killed (K5)

Each methodological component mapped onto known prior work: the transfer-gap object onto an
existing domain-generalization transferability bound; the autocorrelation-based embargo onto
existing block-length / correlogram methods; the regime-aware validation onto existing adaptive
/ bagged cross-validation. The only genuinely unique element was the **private empirical regime
itself** — i.e., data, not method — which cannot be published or reproduced by a third party.

## Structural diagnosis

This kill surfaced the run's central lesson: **reproducible = non-novel; novel = non-reproducible.**
The part reproducible on a public surrogate is exactly the non-novel part already owned by prior
work, while the only special part (the headline magnitude at the private data's scale) is
non-disclosable and therefore not third-party reproducible. The attempt tried to convert a
data/system advantage into a methods contribution, blocked simultaneously by three independent
walls: novelty, reproducibility, and non-disclosure.

## Adversary

- Red-team adversary ran the full 3-round cap and returned **REJECT**; the kill stands.

## Outcome

Candidate **abandoned (K5)**. Note: two citations supporting this kill were later found
**misread** in the WF-6 / WF-7 audits (see those summaries and the close-out); a corrected
re-read upheld the kills on the right sources.

## Anonymization

Domain-only. Described generically as a finance / time-series backtest-validation contribution.
Author-fingerprinting tokens present in the source packet (absolute home-directory paths and a
personal email address) were removed from this summary; the illustrative employer/geo/firm
pattern lists in the source were the grep-gate's own negative-control dictionaries and are not
reproduced here. No real employer, firm, geography, private-system, dataset, or ticker
identifier appears.
