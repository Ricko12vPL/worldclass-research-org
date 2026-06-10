# Note: the prior imposed by M1's "nothing passes round 1" rule

m1.round1_auto_fail: true (the value this note describes; recorded per the v0.2.0 header rule)

## What the rule imposes

Mechanism M1 (adversarial self-play) pairs every constructive output with an adversary and
iterates up to 3 rounds. In v0.1.0 the rule "nothing passes on round 1" was unconditional:
even if the adversary's round-1 verdict was PASS with zero fatal objections, the loop
continued. Formally, this sets the probability of round-1 acceptance to zero regardless of
input quality — a hardcoded rejection prior at round 1, independent of evidence.

Two consequences follow. First, every artifact's acceptance time is at least two rounds, so
rejection counts and iteration counts are inflated by construction, not only by discovered
defects. Second, any statistic of the form "N of M candidates were rejected" computed under
this rule partially reflects the prior rather than the gates' discrimination — which is why
the v0.2.0 calibration study runs both arms (M1-ON and M1-OFF) as an ablation.

## Why it was originally adopted

The rule was adopted in the v1 -> v2 hardening of the org spec as a cheap structural defense
against single-pass rubber-stamping: with one adversarial round, a lenient adversary
instance can wave an artifact through; forcing at least one revise-and-reattack cycle
guarantees that every artifact survives at least one adversarial iteration that begins from
a concrete objection list. The cost (one extra round per artifact) was accepted as the price
of removing the lenient-single-pass failure mode. No measurement of its effect existed at
adoption time; v0.2.0's ablation is the first.

## Status in v0.2.0

The rule is now the configuration parameter `m1.round1_auto_fail` in `org_config.yaml`
(default `true`, preserving v0.1.0 behavior). Its active value must be recorded in every
provenance file header. `src/m1_dryrun.py` (run via `make m1-dryrun`) demonstrates the
differing round-1 behavior of the two values on a toy input.
