# Reproducibility

This document tells a third party how to **inspect and re-run** this organization, and what
can and cannot be reproduced. Read it before drawing any conclusion from the release.

## The run is the dataset

There is no positive result to reproduce. The reproducible object here is the **run itself**:
the documented sequence of verdicts, adversary sign-offs, kills, the integrity HALT, and the
citation-audit corrections. That trail is the empirical content of this release. It lives,
fully anonymized, under `provenance/`. Everything below is about reproducing that trail and
the supporting (non-retracted) software, not about reproducing a finding — because there
isn't one.

## What is in scope for the reproduce claim

The reproduce-from-scratch claim covers **only the retained, non-retracted** artifacts:

1. **The organization itself** — the 38 role definitions in `.claude/agents/` and the
   orchestration manual (`CLAUDE.md`). These are inspectable as text; each role states its
   executable gate, named failure modes, adversary, and handoff target.
2. **The provenance trail** — `provenance/wf1.md` … `provenance/wf7.md`,
   `provenance/closeout.md`, and `provenance/integrity_halt_retraction.md`. Each is a concise,
   anonymized summary of one workflow's verdict, its adversary sign-off, and any HALT.
3. **The simulation harness mechanics** — the `wc_*.py` modules and their test suite, **as
   software**. The harness runs and its self-checks execute. This is separate from the
   *result* the harness produced (see the exclusion below).

## What is OUT of scope (excluded from the reproduce claim)

- **The retracted headline simulation result.** The "lead-is-undefined-at-realistic-scale"
  finding is RETRACTED. Its committed reference and its reproduced transcript disagree on core
  run parameters, so the result was never reproduce-verified. It is provenance-only and is
  **not** part of any reproduce claim. See `provenance/integrity_halt_retraction.md` and
  `MANIFEST.md`. Do not cite it as a finding.
- **Any private-data result.** The abandoned research was motivated by a private,
  non-disclosable dataset/system. None of it is in this release, and none of it is
  reproducible by a third party by design. That non-reproducibility was, in fact, one of the
  three walls that killed the research (see `provenance/closeout.md`).

## How an independent reviewer reproduces the trail

A reviewer who clones this release from scratch can verify the following without any private
data and without any credentials:

1. **Inspect the org.** Confirm `.claude/agents/` contains 38 role definitions and that
   `CLAUDE.md` is the orchestration spec. Confirm each role file carries a gate, a
   failure-mode list, an adversary, and a handoff target. (Structural check; no execution
   needed.)
2. **Read the provenance trail.** Read each `provenance/*.md`. Confirm that every workflow
   summary records (a) a verdict, (b) an adversary sign-off state, and (c) any kill/HALT. The
   summaries are internally consistent with one another (the same kills, the same misreads,
   the same corrections appear across workflows).
3. **Reproduce the harness mechanics.** Run the simulation harness and its test suite from a
   fresh checkout. The harness self-check is expected to **fail on the retracted headline
   parameters** — this is the documented W4 limitation, and reproducing that failure is itself the
   confirmation that the retraction is honest. The retracted result must NOT be reported as
   reproduced.
4. **Check anonymization.** Run a Rule-11-style grep over the release for employer / firm /
   division / geography / private-system / dataset / ticker identifiers. The expected result
   is **zero real-identifier hits** (see "Anonymization gate" below).

## Reproducibility index (retained artifacts → source)

| Retained artifact | What it is | Source-of-truth |
|---|---|---|
| 38 role definitions | the specialist subagents | `.claude/agents/` |
| Orchestration spec | the orchestrator's operating manual | `CLAUDE.md` |
| Provenance: WF-1 … WF-7 | per-workflow anonymized verdict summaries | `provenance/wf1.md` … `wf7.md` |
| Provenance: close-out | the deliberate-halt project close-out | `provenance/closeout.md` |
| Provenance: integrity HALT | the retracted exhibit and why it was retracted | `provenance/integrity_halt_retraction.md` |
| Simulation harness (mechanics only) | `wc_*.py` modules + test suite | original `src/` tree (provenance-only for results) |

> The four figures and the headline simulation numbers produced by the harness are tied to the
> **retracted** result. They are therefore **provenance-only / not evidence** and are not
> indexed here as reproducible findings. See `MANIFEST.md`.

## Anonymization gate (the binding reproducibility precondition)

A two-pass grep gate guards the release: (1) a broad search for the banned identifier classes
(employer, firm, division, geography, private-system name, private-dataset name,
ticker-universe); (2) manual adjudication of every hit to separate a **real identifier** (which
HALTs the release) from permitted non-disclosure meta-language (the words "employer",
"private-system", etc., used only to *describe the non-disclosure rule itself*). The release is
declared reproducible-and-clean only when this gate returns **zero real-identifier hits**.

The concrete forbidden strings are instantiated at run time and are deliberately not written
into any artifact. The anonymized provenance summaries in this release were authored fresh from
the source trail with all author-fingerprinting tokens (absolute home-directory paths, the
author username, and a personal email address) removed.

## Distribution-plan status (no public action taken)

This release is **files plus a distribution plan only**. Nothing has been pushed to a public
remote, tagged publicly, DOI-minted, or announced. A DOI and a public tag are to be created
**only** at the human release sign-off. Until then this directory is a prepared package, not a
published one.

---

## v0.2.0 executable gates

Every v0.2.0 gate is a make target on a fresh clone:

- `make verify-citations` — CFP: field validation, sha256-pinned cache match, verbatim-anchor string match, object-type sign-off merge; exit 0 required.
- `make m1-dryrun` — both values of `m1.round1_auto_fail` produce differing round-1 behavior.
- `make calibration-prereg-check` — tag predates run artifacts; analyze.py unchanged since tag; labels match the pre-run commitment; all 20 corpus hashes match.
- `make calibration-analyze` — regenerates `calibration/RESULTS.md` from frozen inputs (idempotent on the committed verdicts + labels).
