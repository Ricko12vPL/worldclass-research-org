# Provenance — Project close-out (deliberate halt)

**Status:** HALTED — a **deliberate** halt under the per-phase kill criteria, **not a failure of
the system**. No thesis was ever locked; no further probe was authorized.

## The tally (the run, plainly)

- **5 workflows** of candidate research (the five gap-kills, K1–K5).
- On the order of **~95 subagent invocations**, several million subagent tokens, and tens of
  hours of cumulative wall-clock.
- **0 theses locked.**
- **5 gaps killed.**
- **1 simulation result retracted on integrity.**
- **1 publication vehicle downgraded** (from a methods/empirical paper to an OSS release plus a
  case study).

> The organization functioned as designed: it refused to ship five non-contributions and one
> tautological, unverified result. Zero survivors.

## The five kills (generic descriptions only)

- **K1** — a quant-finance backtest-overfitting transfer (probability-of-backtest-overfitting /
  effective-sample-size deflation). Killed at the math level.
- **K2** — a pivot to a post-selection-inference / "inference on winners" framing. The supporting
  simulation was retracted; the magnitude framing was dead.
- **K3** — a winner's-curse contribution vs the full literature. Killed on collision with
  existing winner's-curse and rank-confidence-set work.
- **K4** — an agent-benchmark temporal-validation transfer. Killed on collision with an existing
  temporal expanding-window protocol plus a degenerate purge and confounded out-of-sample window.
- **K5** — a finance / time-series validation contribution leveraging a private data advantage.
  Killed because every method component was already owned; the only unique element was the
  private data itself.

## The structural diagnosis (the reusable lesson)

**Reproducible = non-novel; novel = non-reproducible.** The part reproducible on a public
surrogate is exactly the non-novel part already owned by prior work, while the only special part —
the headline magnitude at the private data's scale — is non-disclosable and therefore not
third-party reproducible. The run repeatedly tried to convert a **data/system advantage** into a
**methods contribution** under a non-disclosure constraint, which is blocked simultaneously by
three independent walls: **novelty** (the methods are all known), **reproducibility** (a
reproduce-from-scratch gate needs public data), and **non-disclosure** (the private resource can
never be published). Five probes was the geometry of those constraints, not bad luck.

## What was retained as reusable

- **The organization itself** — the role definitions plus the orchestration spec, the operating
  standard, and the mechanisms. Domain-agnostic; reusable as-is.
- **The up-front, frozen kill-criteria discipline** — demonstrated value by catching five dead
  ends cheaply, before any drafting or submission.
- **The full audit trail** — every gate verdict, adversary sign-off, and integrity flag — as a
  clean, inspectable record of research judgment under rigor.
- **The structural diagnosis** as a reusable ideation filter (do not attempt to convert a
  private-data advantage into a top-venue methods contribution under non-disclosure).

## Standing gate (outside this system)

A documented yes/no from the relevant compliance/legal authority on whether any result derived
from the private resource may be published at all (even identity-redacted) is a precondition for
any future data-advantage path. Until a documented YES exists, every such path is dead on arrival.
This is recorded as a major flag.

## Anonymization

Domain-only. The private resource is described generically as a non-disclosable private
multi-decade, high-frequency, cross-asset dataset and validated backtest/execution system, tied
to work as an *engineer in a regulated industrial sector*, and is never named. Author-fingerprinting
tokens (absolute home-directory paths, username, personal email) do not appear. No employer, firm,
geography, private-system, dataset, or ticker identifier appears.
