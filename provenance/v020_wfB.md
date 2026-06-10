# v0.2.0 — Workstream B: Citation Fidelity Protocol (CFP)

m1.round1_auto_fail: true (v0.1.0 default; parameter introduced in parallel Workstream E)

## What was built

- `src/cfp/citation_card.schema.json` — Citation Card schema (B1). Required fields include
  `claimed_object_type` (exists because two of three v0.1.0 misreads were wrong-object
  errors) and `scope_conditions` (exists because the third was a scope overclaim).
- `src/cfp/verify_citations.py` — mechanical verifier (B2): per card, field validation,
  SHA-256 pin of the cached source, normalized verbatim-anchor string match (exact, else
  Levenshtein <= 3, OCR tolerance only), and merge of object-type adversary verdicts.
  Output: `provenance/cfp_report.md`. Any failure = exit 1 (HALT). Run via
  `make verify-citations`.
- `.claude/agents/citation-object-adversary.md` — dedicated adversary role (B3): one binary
  question per card — does `claimed_object_type` match what the source defines at the
  locator?
- `provenance/citation_cards/{A1,A2,A3,A4,A5,C-A,C-B}.json` — the five abandonment
  citations re-issued as corrected cards plus the two corrected kill-lines from the wf7
  re-read (B4). Anchors were extracted programmatically from the cached sources (never
  typed by hand). Caches under `provenance/sources/` (3 full-text, 4 abstract-only;
  abstract-only anchors restricted to the abstract).
- Orphan-rule amendment (B5): `CLAUDE.md` (GTOS) and the five citation-issuing role files
  (`literature-lead`, `citation-manager`, `scout`, `policy-analyst`, `methods-inventor`)
  now state: a kill/claim citing a source without a passing citation card is an orphan
  claim -> HALT.

## Verdicts

- Mechanical verification (B2): 7/7 anchors EXACT, 7/7 sha256 OK — `make verify-citations`
  exit 0 (see `provenance/cfp_report.md`).
- Object-type adjudication (B3): round 1 — 6/7 MATCH; **A4 FAILED** (card claimed
  `algorithm`; the source's defining sentence says "estimators of the optimal block size").
  Card corrected to `estimator`; round 2 — MATCH. The wrong-object catch on one of the
  org's own freshly written cards is the protocol functioning as designed, recorded
  without embellishment.
- Verdict set countersigned: citation-manager (see `provenance/cfp_object_verdicts.json`).

## Adversary sign-offs

- citation-object-adversary: 7/7 MATCH (A4 after round-2 correction) — SIGNED.
- citation-manager countersign: SIGNED (A4 countersigned only after correction).

## Gate B (executable)

`make verify-citations` exits 0; all seven cards pass B2 string-match and B3 object-type
sign-off; zero orphan citations remain in `provenance/` (every kill-supporting citation in
the v0.1.0 record now has a card or is superseded by a carded corrected kill-line).
**Gate B: PASS.**

## Deviations

- A4's `claimed_object_type` was corrected once (algorithm -> estimator) after a round-1
  adversary FAIL; recorded above and in the card's `notes`. No other deviations.
