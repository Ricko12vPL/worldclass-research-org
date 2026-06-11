# WF-8 — Honesty review of the release write-up (provenance only)

*This file records a meta-finding about the release prose itself. It lives ONLY in the
provenance trail. No equivalent note appears in `README.md` or `CASE_STUDY.md`: honesty is a
property of the text, not a confession embedded in the text.*

## Finding

During the WF-8 build, the honesty review compared the **headline layer** (the `README.md`
limitations list and the abstract / one-line-result framing) against the **body** of `CASE_STUDY.md`.
The body already stated the deflationary facts in full — Section 5 carried the strongest
objection (reject-everything indistinguishable from a uniform filter at n = 1), the
same-system-produced-both-the-misreads-and-the-audit fact, and the two-audit-pass detail. The
**headline layer was more flattering than the body**:

1. The strongest objection (the uniform-filter indistinguishability at n = 1) appeared only in
   a later section, not in the headline limitations list or the abstract.
2. The W2 framing and the "honest one-line result" credited the system with "its own audit
   caught its own misreads" — a virtue framing — when the neutral fact is that the same system
   produced both the misreads and the audit, so it is a citation defect a later pass surfaced,
   not a creditable self-catch.
3. The abstract / lay summary did not surface that the three-of-five count required **two**
   audit passes (one citation blank/unadjudicated on pass 1, surfacing only on pass 2), so a
   single-pass framing overstated the audit's competence.

## Bounded first-order fix applied (WF-8)

Exactly three edits, no more:

1. **W5 promoted to a 5th headline limitation.** `README.md` "four limitations" → "five limitations"; the
   strongest objection now leads as W5 and was added to the `CASE_STUDY.md` abstract so it
   leads rather than hiding in a later section.
2. **W2 / abstract / one-line-result de-virtued.** "its own audit caught its own misreads"
   replaced with the neutral fact: "three of five kills were later found to rest on misread
   citations," plus the plain statement that the same system produced both the misreads and the
   audit — not a self-catch to be credited.
3. **Two-pass caveat added** to the abstract and lay summary: the three-of-five count required
   two audit passes, so the audit was less competent than a single-pass framing implies.

No other content was altered. No meta-note about the write-up's own stratification was added to
the body; this provenance record is the sole home of that meta-story.

## Anonymization

Domain-only. No employer, firm, division, geography, private-system name, private-dataset name,
venue, or ticker identifier appears. Author-fingerprinting tokens (absolute home-directory
paths, author username, personal email addresses) do not appear.
