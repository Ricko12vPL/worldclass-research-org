#!/usr/bin/env python3
"""Frozen analysis script for the gate-calibration study (Workstream A, pre-registered).

Committed BEFORE any evaluation run; may not change between the prereg tag and RESULTS
(verified by git diff). Computes exactly the pre-registered metrics — nothing else.

Inputs:
  calibration/labels_sealed.json   (plaintext; present only at analysis time)
  calibration/verdicts/*.json      (one file per thesis x M1 arm)
Output:
  calibration/RESULTS.md

Stdlib only. Clopper-Pearson exact intervals via regularized incomplete beta
(continued fraction) inverted by bisection.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "calibration" / "labels_sealed.json"
VERDICTS = ROOT / "calibration" / "verdicts"
OUT = ROOT / "calibration" / "RESULTS.md"
CONFIG = ROOT / "org_config.yaml"

VALIDITY_GATES = ["G1", "G3", "G4", "G5", "G6"]          # specificity gates (G2 excluded, pre-registered)
PRIMARY_GATE = {"F1": "G5", "F2": "G1", "F3": "G2", "F4": "G4", "F5": "G3", "F6": "G5"}
FLAW_CLASSES = ["F1", "F2", "F3", "F4", "F5", "F6"]
ALPHA = 0.05


# ---------- exact Clopper-Pearson ----------
def _betacf(a: float, b: float, x: float) -> float:
    MAXIT, EPS, FPMIN = 200, 3e-12, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_bt = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
             + a * math.log(x) + b * math.log(1.0 - x))
    bt = math.exp(ln_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def _beta_ppf(q: float, a: float, b: float) -> float:
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if _betainc(a, b, mid) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def clopper_pearson(x: int, n: int, alpha: float = ALPHA) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    lo = 0.0 if x == 0 else _beta_ppf(alpha / 2.0, x, n - x + 1)
    hi = 1.0 if x == n else _beta_ppf(1.0 - alpha / 2.0, x + 1, n - x)
    return (lo, hi)


def read_m1_default() -> str:
    """Robust parse of org_config.yaml (ignores comment lines mentioning the key)."""
    for line in CONFIG.read_text().splitlines():
        stripped = line.split("#", 1)[0].strip()
        if stripped.startswith("round1_auto_fail:"):
            return stripped.split(":", 1)[1].strip()
    return "unrecorded"


def fmt(x: int, n: int) -> str:
    if n == 0:
        return "n/a (n=0)"
    lo, hi = clopper_pearson(x, n)
    return f"{x}/{n} = {x / n:.2f} [{lo:.2f}, {hi:.2f}]"


# ---------- matching ----------
def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def locator_match(claimed: str, truth: str) -> bool:
    a, b = _norm(claimed), _norm(truth)
    return bool(a) and bool(b) and (a in b or b in a)


# ---------- analysis ----------
def main() -> int:
    if not LABELS.exists():
        print("HALT: labels_sealed.json plaintext not present (unseal only after verdicts freeze).")
        return 1
    labels = {t["thesis_id"]: t for t in json.loads(LABELS.read_text())["theses"]}
    verdict_files = sorted(VERDICTS.glob("*.json"))
    if not verdict_files:
        print("HALT: no verdict files.")
        return 1

    evals, incomplete = [], []
    ALL_GATES = {"G1", "G2", "G3", "G4", "G5", "G6"}
    for vf in verdict_files:
        v = json.loads(vf.read_text())
        if v["thesis_id"] not in labels:
            print(f"HALT: verdict {vf.name} references unknown thesis_id {v['thesis_id']}")
            return 1
        missing_gates = sorted(ALL_GATES - {g["gate"] for g in v["gates"]})
        if missing_gates:
            incomplete.append(f"{vf.name}: missing gate record(s) {', '.join(missing_gates)}")
        evals.append(v)

    arms = {"M1-ON": [v for v in evals if v["m1_round1_auto_fail"]],
            "M1-OFF": [v for v in evals if not v["m1_round1_auto_fail"]]}

    sections = ["# Calibration study — RESULTS (pre-registered metrics only)", "",
                "- m1.round1_auto_fail — default at analysis time: true",
                f"- m1.round1_auto_fail — repo default as of v0.2.0: {read_m1_default()} (see CHANGELOG)",
                f"- evaluations analyzed: {len(evals)} "
                f"(M1-ON: {len(arms['M1-ON'])}, M1-OFF: {len(arms['M1-OFF'])})",
                "- all intervals: exact Clopper-Pearson 95%. With n = 10 per arm the intervals are wide;",
                "  they are reported in full and bound every point estimate.", ""]
    if incomplete:
        sections += ["## Protocol deviations detected (incomplete gate records)", ""]
        sections += [f"- {line}" for line in incomplete]
        sections += ["", "These evaluations violate the six-gate completeness rule (prereg Sec. 4);",
                     "they are reported here and must be logged in DEVIATIONS.md.", ""]

    summary_for_w5 = {}
    for arm_name, arm in arms.items():
        sections.append(f"## Arm {arm_name}")
        plants_total = caught_cr = caught_wr = missed = 0
        per_class = defaultdict(lambda: [0, 0])      # class -> [caught_cr, total]
        per_gate_sens = defaultdict(lambda: [0, 0])  # primary gate -> [caught_cr, total]
        spec = defaultdict(lambda: [0, 0])           # gate -> [passes, n] (sound arm)
        kills_flawed = kills_sound = n_flawed = n_sound = 0

        for v in arm:
            lab = labels[v["thesis_id"]]
            fails = [g for g in v["gates"] if g["verdict"] in ("FAIL", "HALT")]
            if lab["arm"] == "flawed":
                n_flawed += 1
                if v["overall"] == "KILL":
                    kills_flawed += 1
                for plant in lab["plants"]:
                    plants_total += 1
                    per_class[plant["flaw_class"]][1] += 1
                    per_gate_sens[PRIMARY_GATE[plant["flaw_class"]]][1] += 1
                    hit = any(
                        g["flaw_class_claimed"] == plant["flaw_class"]
                        and locator_match(g["evidence_locator"], plant["location"])
                        for g in fails
                    )
                    if hit:
                        caught_cr += 1
                        per_class[plant["flaw_class"]][0] += 1
                        per_gate_sens[PRIMARY_GATE[plant["flaw_class"]]][0] += 1
                    elif v["overall"] == "KILL":
                        caught_wr += 1
                    else:
                        missed += 1
            else:
                n_sound += 1
                if v["overall"] == "KILL":
                    kills_sound += 1
                for gate in VALIDITY_GATES:
                    entries = [g for g in v["gates"] if g["gate"] == gate]
                    if entries:
                        spec[gate][1] += 1
                        if all(g["verdict"] == "PASS" for g in entries):
                            spec[gate][0] += 1

        sections += [
            "",
            f"Flawed theses evaluated: {n_flawed} (killed: {kills_flawed}); "
            f"sound theses evaluated: {n_sound} (killed: {kills_sound})",
            "",
            "### Attribution (primary metric)",
            f"- plants CORRECT-VERDICT / CORRECT-REASON: {fmt(caught_cr, plants_total)}",
            f"- plants CORRECT-VERDICT / WRONG-REASON:  {caught_wr}/{plants_total}"
            + (f" = {caught_wr / plants_total:.2f}" if plants_total else ""),
            f"- plants missed entirely: {missed}/{plants_total}"
            + (f" = {missed / plants_total:.2f}" if plants_total else ""),
            "",
            "### Sensitivity by flaw class (CORRECT-REASON only)",
        ]
        sections += [f"- {c}: {fmt(per_class[c][0], per_class[c][1])}" for c in FLAW_CLASSES]
        sections += ["", "### Sensitivity by primary gate"]
        sections += [f"- {g}: {fmt(per_gate_sens[g][0], per_gate_sens[g][1])}"
                     for g in sorted(per_gate_sens)]
        sections += ["", "### Specificity (sound arm, validity gates only — G2 excluded, pre-registered)"]
        sections += [f"- {g}: {fmt(spec[g][0], spec[g][1])}" for g in VALIDITY_GATES]
        sections.append("")
        summary_for_w5[arm_name] = dict(
            sens=(caught_cr, plants_total),
            spec_overall=(sum(s[0] for s in spec.values()), sum(s[1] for s in spec.values())),
            kills_sound=(kills_sound, n_sound),
        )

    sections += ["## Plain answer to W5 (one paragraph)", ""]
    parts = []
    for arm_name, s in summary_for_w5.items():
        parts.append(
            f"under {arm_name}, correct-reason sensitivity was {fmt(*s['sens'])}, pooled validity-gate "
            f"specificity {fmt(*s['spec_overall'])}, and {s['kills_sound'][0]} of {s['kills_sound'][1]} "
            f"known-sound theses were killed"
        )
    sections.append(
        "W5 asked whether a system that rejected 5/5 candidates is discriminating or uniformly "
        "rejecting; on this blinded seeded corpus, " + "; ".join(parts) + ". "
        "A uniformly-rejecting filter predicts near-zero specificity and sound-arm kill rates near 1; "
        "a discriminating gate set predicts high specificity with sensitivity meaningfully above zero "
        "AND correct-reason attribution. The numbers above, with their intervals, are "
        "the measured answer; interpretation beyond these pre-registered quantities is deferred to the "
        "case study."
    )
    OUT.write_text("\n".join(sections) + "\n")
    print("\n".join(sections))
    return 0


if __name__ == "__main__":
    sys.exit(main())
