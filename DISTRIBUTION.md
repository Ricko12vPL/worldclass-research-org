# Distribution Plan (PLAN ONLY — nothing ships)

**Status: PLAN ONLY. No public action has been taken or is authorized by this document.**
Nothing in this file is to be pushed, tagged publicly, DOI-minted, mirrored, or announced
until the **Editor-in-Chief (EiC) release sign-off**. This is a prepared package, not a
published one. Authority to execute any step below rests with the human EiC alone (see
`CLAUDE.md` checkpoint #4 — "Submit decision"). Until then every step is a draft procedure.

This plan covers the release described in `README.md`, `MANIFEST.md`, and
`REPRODUCIBILITY.md`: an **abandoned-project case study + reusable OSS artifact**, containing
**no positive research result** and shipping one **RETRACTED / provenance-only** simulation
exhibit. It does not change, soften, or republish any of those qualifications.

---

## 0. Design goal (what this plan must guarantee)

1. **>= 2 independent channels** for the release.
2. The **primary channel resists suspension of any single platform** — if one hosting
   platform takes the artifact down, deletes the account, or goes offline, the release
   remains retrievable from at least one other platform with no loss of content or identity.
3. **No single point of failure**: no channel, account, or organization is load-bearing
   alone for retrieval.
4. **Rule-11 clean**: every channel carries the *same domain-only artifact*; nothing in any
   channel adds an employer / firm / division / geography / private-system / private-dataset /
   ticker-universe identifier. Maximum permitted self-reference: *"engineer in a regulated
   industrial sector"* (and even that is not invoked in any claim).

> "Independent" is defined precisely in §4 to avoid the disguised-single-point-of-failure
> trap (two channels owned by the same account, or two mirrors with one upstream, are NOT
> independent).

---

## 1. Channels (>= 2 independent; the primary is multi-platform by construction)

### PRIMARY channel — the canonical artifact, mirrored across >= 2 independent Git hosts

The primary is **deliberately not a single platform**. It is one logical artifact (the
release tree: agent role files, orchestration spec, provenance trail, licenses, and the
provenance-only harness) published as a public source-control repository, **mirrored to at
least two independent public Git hosting platforms run by different organizations** (for
example, one major commercial Git host **and** one independent/community-governed Git host).

- **P-A — Primary host A** (a public Git hosting platform).
- **P-B — Primary host B** (a *different-organization* public Git hosting platform).

Both carry byte-identical content under the same commit history (the same Git object DAG, so
the content hash chain is identical and verifiable on either). If **either** P-A or P-B is
suspended, taken down, rate-limited, or the account is closed, the canonical artifact is
**still fully retrievable from the other**. This is what makes the *primary itself*
single-platform-failure-resistant, rather than relying on a secondary to absorb a primary
outage.

### SECONDARY channel — archival, immutable, DOI-backed

- **S — An archival deposit on a scholarly archive that mints a persistent identifier (DOI)**
  (e.g. a Zenodo-style research-data archive). This deposit is a frozen snapshot of the exact
  release tree at the tagged release commit, with the DOI as the citable, location-independent
  handle.

The archive is independent of the Git hosts (different operator, different funding/governance,
different failure domain) and provides **immutability + a persistent citable identifier**,
which the Git hosts do not guarantee. A DOI resolves independently of whether any single Git
host is up.

### TERTIARY / OPTIONAL channel — a write-up venue (announcement, not a result)

- **T (optional) — a short write-up at a software-engineering-flavored venue or a personal
  blog** (e.g. a `cs.SE`/workshop-style short note **or** a self-hosted blog post), pointing
  back to the DOI and the mirrored repos.

Strict constraint on T: because the release contains **no positive result and a retracted
exhibit**, any write-up is framed as an **OSS-release + abandoned-project case study
announcement**, never as a finding. It leads with the five limitations (W1–W5) and the RETRACTED
label exactly as `README.md` does. T is a discovery aid only; it is **never** a channel of
record and carries no content that the primary/secondary do not.

**Channel-of-record precedence:** PRIMARY (mirrored repo, by content hash) > SECONDARY (DOI
snapshot). The optional write-up T is **never** authoritative.

---

## 2. Single-platform-failure resilience note (the core requirement)

| Failure event | What still works | Why the release survives |
|---|---|---|
| Primary host A suspends the repo / closes the account | Primary host B still serves the byte-identical repo; DOI snapshot still resolves | Primary is mirrored across two independent-operator Git hosts; identical Git object DAG on both |
| Primary host B suspends the repo / closes the account | Primary host A still serves the repo; DOI snapshot still resolves | Same as above, symmetric |
| **Both** Git hosts down/suspended simultaneously | DOI archival snapshot still resolves and is downloadable | Archive is a different operator + different failure domain; immutable frozen deposit |
| Archive (DOI) offline | Both Git host mirrors still serve the canonical tree | Primary does not depend on the archive for retrieval |
| Write-up venue / blog (T) removed | Primary + secondary unaffected | T is optional, non-authoritative, content-free beyond pointers |
| A single account/credential is lost or compromised | Other platform(s) under separate credentials remain | No shared single account across the independent platforms (see §4) |

**Net:** retrieval of the release survives the loss of **any one platform**, and in the
common case (one Git host down) survives with the *primary still intact*. The plan has **no
single point of failure** for retrieval.

> Honest limit: simultaneous loss of *all three* operators (both Git hosts **and** the
> archive) would defeat any plan; that is a 3-independent-failure event, outside the
> single-platform-failure threat model this gate addresses. Mitigation noted in §6.

---

## 3. Content parity rule (so the mirrors are truly equivalent)

All channels publish **the same domain-only release tree**:

- `README.md`, `MANIFEST.md`, `REPRODUCIBILITY.md`, `LICENSE`, this `DISTRIBUTION.md`,
  the full `provenance/` trail, the agent role files + orchestration spec, and the
  **provenance-only / RETRACTED** harness — each carrying its existing labels unchanged.
- No channel adds, removes, or re-frames a result. The RETRACTED exhibit stays RETRACTED in
  every channel; the "no positive result" framing is identical everywhere.
- Equivalence is verifiable: the Git mirrors share one commit DAG (same hashes); the DOI
  snapshot is taken from the exact tagged release commit and records that commit hash in its
  deposit metadata.

---

## 4. Independence criteria (anti-"disguised single point of failure")

Two channels count as **independent** only if all hold:

1. **Different operating organization** (different company/foundation running the platform).
2. **Different failure domain** (an outage/policy action on one does not mechanically take
   down the other; no shared upstream that, if removed, removes both).
3. **Separately recoverable identity/credentials** (not a single account or single auth
   provider whose loss removes access to both).

Under these criteria: P-A and P-B are independent of each other (criteria 1–3); S is
independent of both P-A and P-B. Therefore the plan provides **>= 3 mutually independent
retrieval points**, of which the *primary alone* already spans 2 independent platforms — so
the gate's "primary resists suspension of one platform" is met *within the primary*, before
the secondary is even counted.

---

## 5. Pre-flight gates that MUST pass before ANY channel is used (still no posting)

These are conditions on execution, to be run **by the EiC / release-engineer at sign-off
time**, not now:

1. **Rule-11 anonymization gate (HARD).** The two-pass grep gate in `REPRODUCIBILITY.md`
   ("Anonymization gate") returns **zero real-identifier hits** across the *exact* tree being
   published. >0 real-identifier hits = **HALT**, no channel is touched. This gate runs once
   per channel target because each channel publishes the tree (the content is identical, so
   one clean pass on the canonical tree + a confirm that mirrors/snapshot match hashes
   suffices).
2. **Retraction-labeling gate.** Confirm the RETRACTED / provenance-only labels are intact in
   the to-be-published tree (`MANIFEST.md` block present; figures + headline numbers still
   marked not-evidence). Missing/weakened label = HALT.
3. **Parity gate.** Confirm all channel targets resolve to the same release commit hash
   (mirrors share the DAG; DOI snapshot metadata records that hash).
4. **EiC sign-off gate.** Explicit human "release" authorization recorded. Absent it, the
   plan stays a plan.

No step in §1 executes until gates 1–4 are all PASS.

---

## 6. Execution order (DRAFT procedure — to run only after EiC sign-off)

1. EiC authorizes release (checkpoint #4). Record the authorization.
2. Run the Rule-11 anonymization gate on the canonical tree → require zero real-identifier
   hits; else HALT.
3. Tag the release commit (a single immutable tag, same hash everywhere).
4. Publish PRIMARY: push the tagged tree to **P-A** and **P-B** (two independent Git hosts).
   Verify both serve identical hashes (parity gate).
5. Publish SECONDARY: deposit the tagged snapshot to the archive; mint the DOI; record the
   DOI back into `LICENSE` / `README.md` only as part of this authorized release (currently
   "not yet minted").
6. (Optional) Publish T (write-up/blog) pointing at the DOI + both mirrors, limitations-first.
7. Post-publish parity re-check: confirm P-A, P-B, and the DOI snapshot all map to the same
   commit hash. Mismatch = pull T (if posted), investigate, do not announce further.
8. **Resilience hygiene (ongoing):** keep both Git mirrors in sync on any future authorized
   update (push to both, or HALT the update); never let the two mirrors diverge, since
   divergence silently re-introduces a single point of failure. The DOI snapshot is immutable
   per version; a new version gets a new DOI, never an in-place overwrite.

> Triple-loss mitigation (from §2's honest limit): the DOI archive's own preservation policy
> (independent long-term storage) plus the two Git mirrors is the accepted residual posture;
> further redundancy (a fourth platform) is available but not required to pass this gate.

---

## 7. What this plan deliberately does NOT do

- Does **not** post, push, tag publicly, mint a DOI, or announce anything now.
- Does **not** name any platform-as-operator in a way that ties the release to an employer,
  firm, division, geography, or private system. Platform examples are generic and
  interchangeable; the requirement is *independence*, not any specific vendor.
- Does **not** introduce any new content, result, or claim into any channel beyond the
  already-prepared, already-labeled, domain-only release tree.
- Does **not** re-frame the retracted exhibit or the "no positive result" status in any
  channel.
- Does **not** depend on a single channel, a single account, or a single operator.

---

## 8. Mapping to the gate

- **>= 2 independent channels:** PRIMARY (mirrored across P-A + P-B) and SECONDARY (DOI
  archive) — three mutually independent retrieval points (§1, §4).
- **Primary resists single-platform suspension:** the primary is itself two
  independent-operator Git hosts with identical content; loss of either leaves the primary
  intact (§1, §2).
- **No single point of failure:** retrieval survives loss of any one platform (§2 table).
- **Rule 11 / zero private data:** content-parity + anonymization gate; domain-only across all
  channels (§3, §5).
- **Nothing ships until EiC approval:** PLAN ONLY banner + sign-off gate (header, §5, §6).
