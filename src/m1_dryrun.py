#!/usr/bin/env python3
"""M1 round-1 prior dry-run (Workstream E, Gate E).

Simulates the M1 adversarial self-play loop's round-1 decision on a toy input and
shows that the two values of m1.round1_auto_fail produce different round-1 behavior.

Usage:
    python3 src/m1_dryrun.py                          # read org_config.yaml
    python3 src/m1_dryrun.py --round1-auto-fail=false # explicit override
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "org_config.yaml"

# Toy input: the adversary's verdicts per round for a hypothetical clean artifact.
# Round 1 already comes back clean (PASS, zero fatal objections).
TOY_ROUNDS = [
    {"round": 1, "verdict": "PASS", "fatal_objections": 0},
    {"round": 2, "verdict": "PASS", "fatal_objections": 0},
]


def read_flag() -> bool:
    for line in CONFIG.read_text().splitlines():
        stripped = line.split("#", 1)[0].strip()
        if stripped.startswith("round1_auto_fail:"):
            return stripped.split(":", 1)[1].strip().lower() == "true"
    raise SystemExit("HALT: m1.round1_auto_fail not found in org_config.yaml")


def simulate(auto_fail: bool) -> list[str]:
    log = [f"m1.round1_auto_fail={str(auto_fail).lower()}  (provenance-header value)"]
    for r in TOY_ROUNDS:
        clean = r["verdict"] in ("PASS", "MINOR") and r["fatal_objections"] == 0
        if r["round"] == 1 and clean and auto_fail:
            log.append(
                f"  round 1: adversary verdict={r['verdict']} (0 fatal) -> RECORDED but NOT accepted "
                "(rejection prior in effect); loop continues to round 2"
            )
            continue
        if clean:
            log.append(f"  round {r['round']}: adversary verdict={r['verdict']} (0 fatal) -> ACCEPTED; loop exits")
            break
        log.append(f"  round {r['round']}: verdict={r['verdict']} -> revise and continue")
    return log


def main() -> int:
    override = None
    for arg in sys.argv[1:]:
        if arg.startswith("--round1-auto-fail="):
            override = arg.split("=", 1)[1].lower() == "true"
    flag = read_flag() if override is None else override
    for line in simulate(flag):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
