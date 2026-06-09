# Provenance — WF-3 (Novelty collision pass)

**Phase:** P0/P2 novelty collision check (M4).
**Candidate under test:** a winner's-curse / post-selection-inference contribution, checked
against the existing literature.

## Verdict trail

- **decision: KILL.**
- Adversarial self-play: **3 rounds used**; **red-team final: REJECT.**
- Supporting reviews rated **MAJOR**.

## Why it was killed (K3)

The contribution collided with established prior work on valid inference for the winner under
arbitrary dependence (a flexible post-selection-inference correction demonstrated on a public
model-evaluation leaderboard, returning a non-singleton winner-identity confidence set), and on
rank confidence sets. The proposed differentiator was already occupied. A citation-hygiene note
was logged on this pass (a locator/numbering caveat and a selective-framing caveat), both later
folded into the WF-6 audit.

## Adversary

- Red-team adversary ran the full 3-round cap and returned **REJECT**; the kill stands on the
  collision.

## Outcome

Candidate **abandoned (K3)**. Note: the citation underpinning this kill was later confirmed
**sound** in the WF-6 audit (this was one of the two kills whose original citation held up).

## Anonymization

Domain-only. Described generically as a winner's-curse / post-selection-inference contribution
versus public-leaderboard prior art. No employer, firm, geography, private-system, dataset, or
ticker identifier appears.
