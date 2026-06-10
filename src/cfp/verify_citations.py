#!/usr/bin/env python3
"""CFP mechanical citation verifier (org v0.2.0, Workstream B2).

Run from the repo root:  python3 src/cfp/verify_citations.py

For every card in provenance/citation_cards/*.json:
  1. validates required fields against the schema's requirements (stdlib only),
  2. recomputes the SHA-256 of the cached source and compares it to the card,
  3. normalizes whitespace/unicode in both cache and anchor and string-matches
     the verbatim anchor (exact, else Levenshtein distance <= 3 — OCR tolerance only),
  4. merges object-type adversary verdicts from provenance/cfp_object_verdicts.json
     (a card without a signed object-type verdict is PENDING and fails the gate).

Any failure => exit 1 (HALT) naming the card. Output: provenance/cfp_report.md.
No third-party dependencies; no network access (caches only).
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CARDS_DIR = ROOT / "provenance" / "citation_cards"
VERDICTS_PATH = ROOT / "provenance" / "cfp_object_verdicts.json"
REPORT_PATH = ROOT / "provenance" / "cfp_report.md"
CONFIG_PATH = ROOT / "org_config.yaml"

REQUIRED = [
    "card_id", "source_id", "verbatim_anchor", "locator", "claimed_object_type",
    "scope_conditions", "use_in_argument", "source_cache", "source_sha256",
    "cache_scope", "used_by",
]
OBJECT_TYPES = {
    "bound", "protocol", "metric", "algorithm", "estimator",
    "assumption", "empirical-result", "definition",
}
MAX_ANCHOR_WORDS = 25
MAX_LEV = 3

_PUNCT_MAP = {
    "‘": "'", "’": "'", "“": '"', "”": '"',
    "–": "-", "—": "-", "−": "-", " ": " ",
    " ": " ", " ": " ", " ": " ",
}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    for src, dst in _PUNCT_MAP.items():
        text = text.replace(src, dst)
    return re.sub(r"\s+", " ", text).strip()


def levenshtein_leq(a: str, b: str, k: int) -> bool:
    if abs(len(a) - len(b)) > k:
        return False
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        row_min = cur[0]
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
            row_min = min(row_min, cur[j])
        if row_min > k:
            return False
        prev = cur
    return prev[-1] <= k


def match_anchor(anchor: str, text: str) -> str | None:
    """Return 'EXACT', 'LEV<=3', or None."""
    if anchor in text:
        return "EXACT"
    tokens = anchor.split()
    probe = " ".join(tokens[:4]) if len(tokens) >= 4 else anchor
    start = 0
    while True:
        idx = text.find(probe, start)
        if idx == -1:
            break
        for length in range(max(1, len(anchor) - MAX_LEV), len(anchor) + MAX_LEV + 1):
            window = text[idx: idx + length]
            if levenshtein_leq(window, anchor, MAX_LEV):
                return f"LEV<={MAX_LEV}"
        start = idx + 1
    return None


def read_m1_flag() -> str:
    """Naive parse of org_config.yaml for the m1.round1_auto_fail value (E1 header rule)."""
    try:
        for line in CONFIG_PATH.read_text().splitlines():
            stripped = line.split("#", 1)[0].strip()
            if stripped.startswith("round1_auto_fail:"):
                return stripped.split(":", 1)[1].strip()
    except OSError:
        pass
    return "unrecorded"


def validate_fields(card: dict) -> list[str]:
    errors = []
    for field in REQUIRED:
        if field not in card or card[field] in (None, ""):
            errors.append(f"missing field: {field}")
    if errors:
        return errors
    if not re.match(r"^(doi:10\.|arXiv:)\S+$", card["source_id"]):
        errors.append("source_id is not a doi:10.... / arXiv:... identifier")
    if len(card["verbatim_anchor"].split()) > MAX_ANCHOR_WORDS:
        errors.append(f"verbatim_anchor exceeds {MAX_ANCHOR_WORDS} words")
    if card["claimed_object_type"] not in OBJECT_TYPES:
        errors.append(f"claimed_object_type not in taxonomy: {card['claimed_object_type']}")
    if not isinstance(card["locator"], dict) or "section" not in card["locator"]:
        errors.append("locator must be an object with at least 'section'")
    if card["cache_scope"] not in ("full-text", "abstract-only"):
        errors.append("cache_scope must be full-text|abstract-only")
    if not re.match(r"^[a-f0-9]{64}$", card["source_sha256"]):
        errors.append("source_sha256 is not a sha256 hex digest")
    return errors


def main() -> int:
    card_paths = sorted(CARDS_DIR.glob("*.json"))
    if not card_paths:
        print(f"HALT: no citation cards found under {CARDS_DIR.relative_to(ROOT)}")
        return 1

    verdicts = {}
    if VERDICTS_PATH.exists():
        for entry in json.loads(VERDICTS_PATH.read_text()).get("verdicts", []):
            verdicts[entry["card_id"]] = entry

    rows, failures = [], []
    for path in card_paths:
        try:
            card = json.loads(path.read_text())
        except json.JSONDecodeError as exc:
            failures.append(f"{path.name}: invalid JSON ({exc})")
            rows.append((path.stem, "-", "INVALID-JSON", "-", "-", "FAIL"))
            continue
        cid = card.get("card_id", path.stem)

        field_errors = validate_fields(card)
        sha_ok = anchor_verdict = "-"
        if not field_errors:
            cache = ROOT / card["source_cache"]
            if not cache.exists():
                field_errors.append(f"cache missing: {card['source_cache']}")
            else:
                digest = hashlib.sha256(cache.read_bytes()).hexdigest()
                sha_ok = "OK" if digest == card["source_sha256"] else "MISMATCH"
                if sha_ok != "OK":
                    field_errors.append("source_sha256 does not match cached file")
                anchor_verdict = match_anchor(
                    normalize(card["verbatim_anchor"]), normalize(cache.read_text(errors="replace"))
                ) or "NO-MATCH"
                if anchor_verdict == "NO-MATCH":
                    field_errors.append("verbatim_anchor not found in cached source (lev>3)")

        obj = verdicts.get(cid)
        if obj is None:
            obj_status = "PENDING-ADVERSARY"
            field_errors.append("no object-type adversary verdict on file")
        elif obj.get("object_type_match") is True:
            obj_status = f"MATCH (signed: {obj.get('adversary', '?')})"
        else:
            obj_status = "MISMATCH"
            field_errors.append("object-type adversary verdict: MISMATCH")

        status = "PASS" if not field_errors else "FAIL"
        if field_errors:
            failures.append(f"{cid}: " + "; ".join(field_errors))
        rows.append((cid, card.get("source_id", "?"), anchor_verdict, sha_ok, obj_status, status))

    lines = [
        "# CFP report — mechanical citation verification (B2 + B3)",
        "",
        f"- cards checked: {len(rows)}",
        f"- m1.round1_auto_fail: {read_m1_flag()}  (provenance-header rule, Workstream E1)",
        f"- verdict: {'PASS' if not failures else 'HALT'}",
        "",
        "| card | source | anchor | sha256 | object-type | status |",
        "|---|---|---|---|---|---|",
    ]
    lines += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in rows]
    if failures:
        lines += ["", "## Failures (HALT)", ""] + [f"- {f}" for f in failures]
    REPORT_PATH.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
