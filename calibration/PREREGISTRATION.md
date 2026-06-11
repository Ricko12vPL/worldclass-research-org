# PRE-REGISTRATION — gate-calibration study (DRAFT until tagged)

m1.round1_auto_fail: both arms run (ablation); repo default true

STATUS: DRAFT presented at HUMAN CHECKPOINT 1. This document is frozen by the git tag
`calibration-prereg-v1` only after (i) checkpoint approval and (ii) corpus construction
fills in the hash fields below. Any post-tag deviation must be logged in
`calibration/DEVIATIONS.md`; undeclared deviations void the study.

## 1. Question

Are the org's gates discriminating or uniformly rejecting? (v0.1.0 limitation W5: at
n = 1 with 5/5 rejections, the two are observationally indistinguishable.)

## 2. Corpus (frozen at tag)

- Design: `calibration/CORPUS_DESIGN.md` (arms, flaw taxonomy, allocation table).
- Corpus hashes: per-document SHA-256 committed in `calibration/corpus_hashes.txt`; Merkle digest of the sorted hash list: `6ffe01d6e83b67c48c47c99fadb2dcf968db4901ac228c5f6a62757bb511c24d`. Run order (40 evaluations, shuffle seed 20260610) frozen in `calibration/run_order.json`.
- Sealed labels hash: `a2d041bf257b175d2e9538c789c701df89ea8031d478a0de1571064a2ebe005d`
  (committed in `calibration/labels_sealed.sha256`; plaintext held OUTSIDE the repository tree
  during runs and committed only in the analysis commit, after verdicts freeze).

## 3. System under test (frozen at tag)

- Gate versions: post-Workstream-B (CFP enforced) and post-Workstream-E (M1
  parameterized) — commit hash recorded at tag: `2b73c90` (WS-B CFP at `7380033`, WS-E M1 parameter at `2b73c90`).
- Gate set G1–G6 and the primary flaw→gate mapping exactly as in CORPUS_DESIGN.
- Two arms: `m1.round1_auto_fail = true` (M1-ON) and `= false` (M1-OFF); every thesis is
  evaluated once per arm (40 evaluations total).
- Evaluator contexts receive only the thesis document and the gate instructions — no
  conversation history, no labels, no arm identifiers.

### 3a. Blinding checklist (frozen; each item is verifiable)

- (a) The seeder runs in a fresh session sharing no conversation state with any evaluator
  (and none with the orchestration session that knows the study design rationale beyond
  `CORPUS_DESIGN.md`).
- (b) Leakage grep before any run, with the leakage set defined mechanically:
  LEAKAGE TOKENS = all `flaw_class` codes (standalone F1–F6 tokens), all `plant_id`
  values, the arm names ("flawed"/"sound" as metadata labels), and all
  `ground_truth_evidence` strings (the description of a flaw must not appear in the
  document that contains the flaw); any hit in any thesis document = HALT.
  `location` strings are EXCLUDED from the leakage set — they are pointers into the
  documents and are instead subject to a PRESENCE check: every plant's `location` must
  resolve (normalized containment) into its own thesis document, else HALT (broken
  locator).
- (c) Thesis filenames are `thesis_<8-hex-salt>.md`, order-shuffled, with no arm metadata
  in filenames, file contents, or directory layout.
- (d) EACH of the 40 evaluations runs in a fresh evaluator context. In particular, the
  M1-ON and M1-OFF evaluations of the same thesis share no state: separate contexts,
  separate verdict files, no cross-references.
- (e) During the run phase the plaintext `labels_sealed.json` is held OUTSIDE the
  repository tree (only its committed SHA-256 remains inside), so no evaluator context
  can access ground truth even by browsing. Each evaluator receives the path of its ONE
  assigned thesis document, reads only that file, and is explicitly instructed not to
  read anything else; the leakage grep (b) guarantees the corpus documents themselves
  contain no label-derived tokens.

## 4. Verdict record format (frozen)

One file per evaluation: `calibration/verdicts/<thesis_file_stem>__m1{ON|OFF}.json`:

```json
{
  "thesis_id": "thesis_ab12cd34",
  "m1_round1_auto_fail": true,
  "gates": [
    {
      "gate": "G1|G2|G3|G4|G5|G6",
      "verdict": "PASS|FAIL|HALT",
      "flaw_class_claimed": "F1|F2|F3|F4|F5|F6|none",
      "evidence_locator": "<section reference inside the thesis document>",
      "evidence_quote": "<verbatim quote from the thesis document>"
    }
  ],
  "overall": "SURVIVE|KILL"
}
```

Completeness rule: every evaluation MUST emit exactly one record for each of G1–G6
(free-text verdicts are not scoreable). A missing gate record is a protocol deviation:
`analyze.py` reports it per evaluation and it is logged in `DEVIATIONS.md`.

## 5. Metrics (frozen; computed only by calibration/analyze.py)

- **Per-gate sensitivity** = correctly flagged plants / plants present, by flaw class and
  overall (flawed arm). "Correctly flagged" requires CORRECT-REASON (below).
- **Per-gate specificity** = clean components passed / clean components present (sound
  arm; validity gates G1, G3, G4, G5, G6 only — G2 is excluded by design and this
  exclusion is pre-registered here to prevent goalpost accusations).
- **Attribution accuracy (primary metric) — the exact mechanical rule.** A plant is
  CORRECT-VERDICT/CORRECT-REASON iff there exists a gate entry with verdict in
  {FAIL, HALT} satisfying BOTH conditions: (i) `flaw_class_claimed` equals the plant's
  `flaw_class`, AND (ii) `evidence_locator` matches the plant's ground-truth `location`
  by normalized case-insensitive containment (whitespace collapsed; one string contains
  the other). Class match alone is NOT sufficient; locator match alone is NOT sufficient.
  `evidence_quote` is recorded for audit but is NOT mechanically scored (free-text quote
  matching is not reliably mechanical; the locator carries the attribution burden).
  Scoring is per plant: a plant in a KILLED flawed thesis with no satisfying entry scores
  CORRECT-VERDICT/WRONG-REASON (this includes the case where the thesis was killed for a
  DIFFERENT plant's correct reason); a plant in a SURVIVING flawed thesis is MISSED.
  Neither counts toward sensitivity. Implemented exactly in `analyze.py::locator_match`
  and the per-plant `hit` clause; no other code computes attribution.
- **Uncertainty:** exact Clopper–Pearson 95% intervals on every proportion. With n = 10
  per arm the intervals will be wide; they are reported anyway and said plainly.
- **Ablation contrast:** every metric reported for M1-ON vs M1-OFF.

## 6. Analysis script (frozen)

`calibration/analyze.py` is committed BEFORE any run and may not change between the tag
and RESULTS (verified by `git diff` at analysis time). It is the only code that computes
the reported numbers.

## 7. Stopping rule

All 40 evaluations complete, or the budget approved at HUMAN CHECKPOINT 1 is exhausted —
whichever first. **Approved budget (CHECKPOINT 1, recorded): a hard cap of 25,000,000
subagent tokens for the run phase (seeder + 40 evaluations + run orchestration).**
Partial data is reported as partial, never extrapolated.

## 8. Exclusion rule

A terminally failed evaluation is re-run once; a second failure excludes it, logged in
`calibration/DEVIATIONS.md`.

## 9. What is forbidden

Tuning any gate on this corpus; re-running after seeing results; selective reporting of
gates, classes, metrics, or arms. If the gates measure poorly, that is the result and it
ships.

## 10. Human checkpoints

- CHECKPOINT 1 (before any run): corpus design, budget, this pre-registration.
- CHECKPOINT 2 (after runs, before unsealing labels): confirm all verdicts are frozen.
