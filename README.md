# A Rigor-Gated Multi-Agent Research Organization — OSS Release + Abandoned-Project Case Study

**Status: this is an abandoned-project case study, not a research result.**
Across its first documented end-to-end run, this system generated candidate research
theses and **abandoned every one of them**. There is no surviving paper, no validated
finding, and no measured success rate. What ships here is (1) a reusable, domain-agnostic
software artifact and (2) an honest, warts-first account of a run in which the system
deflated its own narrative.

If you are looking for a positive result, there isn't one. That absence **is** the artifact.

---

## What this is

A **domain-agnostic, rigor-gated multi-agent research organization**: a set of role-played
agents plus an orchestration spec, designed to run a research lifecycle (ideation →
thesis lock → literature → methodology/pre-registration → execution → drafting → review →
production → submission package) under explicit, executable quality gates.

Concretely the artifact is:

- **38 specialist subagents** (role definitions in `.claude/agents/`), each carrying its own
  executable pass/fail gate, a named-failure-mode list, a designated adversary, and kill
  authority to HALT the pipeline.
- **1 orchestrator role** (the operating manual, `CLAUDE.md`), which routes work through the
  phases, enforces the handoff topology, and stops at human checkpoints.
- A **God-Tier Operating Standard (GTOS)** inherited by every role: (1) every gate is an
  executable script or an unambiguous yes/no; (2) every role keeps a named-failure-mode
  list; (3) self-verification before handoff; (4) calibration discipline (every claim
  tagged `proof | empirical | analogical | speculative`, confidence never exceeding tier);
  (5) adversarial pairing — nothing certifies itself; (6) provenance — orphan claims HALT;
  (7) kill authority.
- **Six mechanisms (M1–M6):** adversarial self-play (M1, capped at 3 rounds, nothing passes
  round 1); a pre-registration freeze (M2); a reproduce-from-scratch gate (M3); a novelty
  collision check (M4); a paper-level calibration scorecard (M5); and per-phase kill
  criteria (M6).

## What this is NOT

- **NOT a methods paper.** No methodological contribution is claimed.
- **NOT a measurement.** This run is **n = 1**. It is an **existence demonstration** that the
  gates can fire on the system's own work, nothing more. There is no "kill rate," no
  "fraction," no "how often." A rate claim would require a controlled, pre-registered,
  multi-run study, which was not done.
- **NOT a self-certification.** A system reporting favorably on its own rigor is exactly the
  self-certification failure mode the standard forbids. This release therefore does not
  assert that "the rigor works." It documents where the rigor **failed**, including failing
  on itself.

## The honest one-line result

> On its first full run, the organization produced **zero surviving theses**: five candidate
> research gaps were killed and one publication vehicle was downgraded; and **three of five
> kills were later found to rest on misread citations** — surfaced by the same system that
> produced them (not a self-catch to be credited), and reaching that count required **two
> audit passes** (one citation was blank/unadjudicated on pass 1 and surfaced only on pass 2),
> so the audit was less competent than a single-pass framing would imply.

## The five warts (the headline)

This release leads with its failures, not its features.

1. **W1 — It abandoned everything.** Across one documented run the org generated and abandoned
   every candidate: five gap-kills plus one vehicle downgrade. Zero survivors.
2. **W2 — Three of five kills rested on misread citations.** A later audit pass found that
   **three of five abandonment-citations were misread** — a convex-hull scope overclaim, a
   bandwidth-mistaken-for-a-block-length object error, and a wrong-object error (a risk
   *metric* cited as if it were a validation *protocol*). The **same system** produced both
   the misreads and the audit that surfaced them, so this is **not** a self-catch to be
   credited; it is a citation defect that a later pass happened to surface.
3. **W3 — A correct re-read upheld the kills on the right sources.** After the misreads were
   caught, a corrected re-read confirmed the abandonments stood — but on **different, correctly
   read prior work** than originally cited. The conclusions survived; the original reasoning
   did not.
4. **W4 — The flagship integrity exhibit failed its own verifier.** The simulation intended to
   showcase the system catching its own error **itself failed the system's reproducibility
   check** (its committed reference and its reproduced transcript disagree on core parameters).
   The proof-of-self-policing did not survive self-policing. It is shipped **RETRACTED /
   provenance-only**, never as evidence.
5. **W5 — At n = 1, a reject-everything gate is indistinguishable from a uniform filter.** A
   gate that rejects 5/5 candidates is observationally indistinguishable from a
   uniformly-rejecting filter (or from a correctly-discerning one); nothing here rules out
   that the gates simply reject everything. Separating discernment from indiscriminate
   rejection would require a controlled multi-run study with known-good and known-bad inputs,
   which was not done.

## The credible contribution (narrow, on purpose)

A reproducible software artifact **plus** an honest account of a system that deflated its own
narrative. Nothing wider is claimed. The structural lesson the run surfaced — do not try to
convert a private-data advantage into a public methods contribution under a non-disclosure
constraint, because novelty, reproducibility, and disclosure walls then collide — is offered
as a reusable ideation filter, not as a validated finding.

## How to run it

This is a Claude Code agent organization. To exercise it yourself:

1. **Inspect the roles.** Read the 38 role definitions in `.claude/agents/` and the
   orchestration manual `CLAUDE.md`. Each role file states its gate, failure modes, adversary,
   and handoff target.
2. **Read the run, not just the code.** The most informative artifact is the **provenance
   trail** under `provenance/`, which records, per workflow, the verdicts, the adversary
   sign-offs, the integrity HALT and its retraction, and the citation-audit corrections.
   See `REPRODUCIBILITY.md` — *the run is the dataset*.
3. **Trigger an autonomous run** (optional). With Claude Code and the org spec in place, a run
   is initiated by the documented trigger and a single one-sentence domain choice; the
   orchestrator then drives the lifecycle and stops only at the human checkpoints. Expect it
   to be expensive (hundreds of agent invocations) and to **kill ideas**, which is the
   intended behavior, not a malfunction.

> Autonomy ends at a submission-ready package. The system never performs the "publish",
> "submit", or "release" action itself; those remain human decisions.

## Reproducibility scope (read this before citing anything)

The reproducible claim covers only the **retained, non-retracted** artifacts: the agent role
files, the orchestration spec, the provenance trail, and the (non-headline) simulation harness
mechanics. The **retracted simulation result is explicitly excluded** from every reproducibility
claim and ships as provenance only. See `REPRODUCIBILITY.md` and `MANIFEST.md`.

## Anonymization

Every file in this release is **domain-only**. No employer, division, geography, private-system
name, dataset name, firm, venue, or ticker-universe identifier appears anywhere. The maximum
self-reference permitted, and not actually invoked in any claim here, is the generic phrase
*"engineer in a regulated industrial sector."* The private data/system that motivated (and
ultimately blocked) the abandoned research is referred to only generically and is never named.

## License

- **Documentation** (this README, `REPRODUCIBILITY.md`, `MANIFEST.md`, the provenance
  summaries, and the agent/spec prose) is licensed **CC BY 4.0**.
- **Any code** shipped or referenced is under a permissive code license (MIT); see `LICENSE`.

## Files in this release

See `MANIFEST.md` for the full index, including what is **provenance-only / RETRACTED**.
