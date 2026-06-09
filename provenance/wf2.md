# Provenance — WF-2 (Framing pivot + simulation)

**Phase:** P1 framing pivot.
**Candidate under test:** a pivot toward a post-selection-inference / "inference on winners"
framing — establishing identifiability of the top-ranked candidate in a leaderboard — supported
by a simulation.

## Verdict trail

- The framing pivot was attempted and a supporting **simulation** was run to demonstrate that
  the apparent lead is undefined ("contrast collapse") at realistic scale.
- The simulation's headline was **RETRACTED** on an integrity flag (see
  `integrity_halt_retraction.md`): the committed frozen reference and the reproduced transcript
  disagree on core run parameters, so the headline was never reproduce-verified, and an adversary
  showed the collapse was hard-wired by the data-generating process (a tautological setup) rather
  than discovered.
- The magnitude-of-effect framing was also dead: zero of the simulated cells were informative.

## Adversary

- The integrity flag was raised by the last-authority role and is recorded as a HALT; the
  retraction supersedes the simulation fields of this workflow's packet.

## Outcome

Pivot **abandoned (K2)**; supporting simulation **RETRACTED / provenance-only**. The
winner's-curse line was subsequently killed on independent grounds in WF-3.

## Anonymization

Domain-only. Described generically as a post-selection-inference / inference-on-winners framing.
Author-fingerprinting tokens present in the source packet (absolute home-directory paths) were
removed from this summary. No employer, firm, geography, private-system, dataset, or ticker
identifier appears.
