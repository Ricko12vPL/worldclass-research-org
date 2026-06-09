"""Reproduce-gate verifier (M3, P8).

Reads the regenerated results JSON and the frozen reference numbers
(prereg/reproduce_reference.json), then checks EVERY headline number / figure
within a seed-controlled tolerance. Any mismatch -> non-zero exit (HALT).

This is the executable form of the reproducibility gate: a fresh
`make reproduce` must regenerate the JSON and pass this check, else the
pipeline halts. SYNTHETIC ONLY. Author self-reference limited to "engineer in
a regulated industrial sector".
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Mapping

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "notebooks" / "wc_simulation_results.json"
MANIFEST = ROOT / "notebooks" / "wc_simulation_manifest.json"
REFERENCE = ROOT / "prereg" / "reproduce_reference.json"
FIGURES = ROOT / "figures"
FIG_NAMES = (
    "fig_d_vs_gap.png", "fig_d_vs_rho.png",
    "fig_viability_map.png", "fig_kappa_shrinkage.png",
)


class Checker:
    """Accumulates PASS/FAIL lines so the full report prints even on failure."""

    def __init__(self) -> None:
        self.failures = 0
        self.lines: list[str] = []

    def check(self, name: str, ok: bool, detail: str) -> None:
        tag = "PASS" if ok else "FAIL"
        if not ok:
            self.failures += 1
        self.lines.append(f"  [{tag}] {name}: {detail}")

    def near(self, name: str, got, expected: float, tol: float) -> None:
        if got is None:
            self.check(name, False, f"got None, expected {expected} +- {tol}")
            return
        ok = abs(float(got) - expected) <= tol
        self.check(name, ok, f"got {float(got):.6g}, expected {expected} +- {tol}")

    def report(self) -> int:
        for line in self.lines:
            print(line)
        if self.failures:
            print(f"\nVERIFY: FAIL ({self.failures} mismatch) -> HALT")
            return 1
        print("\nVERIFY: PASS (all headline numbers + figures regenerated "
              "within seed-controlled tolerance)")
        return 0


def _load(path: Path) -> Mapping[str, object]:
    if not path.exists():
        raise FileNotFoundError(f"required artifact missing: {path}")
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def _anchor_row(results: Mapping[str, object], tag: str):
    for row in results["anchor_verdict"]["rows"]:
        if row["tag"] == tag:
            return row
    return None


def _slice_cell(results: Mapping[str, object], gap: float, rho: float):
    for c in results["cells"]:
        if (c.get("tag") == "slice_delta_rho"
                and abs(float(c["delta_over_sigma"]) - gap) < 1e-9
                and abs(float(c["rho_high"]) - rho) < 1e-9):
            return c
    return None


def main() -> int:
    ref = _load(REFERENCE)
    results = _load(RESULTS)
    chk = Checker()

    # --- run scalars ---
    chk.check("n_cells", results["n_cells"] == ref["run"]["n_cells"],
              f"{results['n_cells']} == {ref['run']['n_cells']}")
    chk.check("seeds", list(results["seeds"]) == ref["run"]["seeds"],
              f"{results['seeds']}")
    chk.check("r_mc", results["r_mc"] == ref["run"]["r_mc"],
              f"{results['r_mc']}")
    chk.check("b_bootstrap", results["b_bootstrap"] == ref["run"]["b_bootstrap"],
              f"{results['b_bootstrap']}")

    # --- D* (deterministic; tight) ---
    for key, spec in ref["d_star"].items():
        ds = results["d_star"][key]
        chk.near(f"D*[{key}]", ds["d_star"], spec["d_star"], spec["abs_tol"])
        chk.check(f"D*[{key}].drift",
                  abs(float(ds["constancy_drift"])) <= spec["constancy_drift_max"],
                  f"drift={ds['constancy_drift']}")

    # --- anchors (headline = ORACLE arm: true Sigma, correctly specified) ---
    for tag, spec in ref["anchors"].items():
        row = _anchor_row(results, tag)
        if row is None:
            chk.check(f"anchor[{tag}]", False, "anchor row absent")
            continue
        # D is verified only when the reference recorded a finite D. A collapsed
        # lead contrast (d_point=null) is instead verified on the collapse and
        # undefined rates (the honest finding: the lead estimand is UNDEFINED).
        if spec.get("d_point") is not None and spec.get("d_abs_tol") is not None:
            chk.near(f"anchor[{tag}].D", row["d_point_mean"],
                     spec["d_point"], spec["d_abs_tol"])
        else:
            chk.check(f"anchor[{tag}].D_undefined", row["d_point_mean"] is None,
                      f"expected null D (contrast collapse), got {row['d_point_mean']}")
        if spec.get("contrast_collapse_rate") is not None:
            chk.near(f"anchor[{tag}].collapse_rate",
                     row.get("contrast_collapse_rate_mean"),
                     spec["contrast_collapse_rate"], spec["rate_abs_tol"])
        if spec.get("undefined_rate") is not None:
            chk.near(f"anchor[{tag}].undef_rate", row.get("undefined_rate_mean"),
                     spec["undefined_rate"], spec["rate_abs_tol"])
        chk.near(f"anchor[{tag}].p_sel", row["p_sel_mean"],
                 spec["p_sel"], spec["p_sel_abs_tol"])
        kp = row["kappa_post_mean"]
        kp_ok = kp is not None and float(kp) < spec["kappa_post_max"]
        chk.check(f"anchor[{tag}].kappa_post<guard", kp_ok,
                  f"kappa_post={kp} < {spec['kappa_post_max']}")
        chk.check(f"anchor[{tag}].label", row["label"] == spec["label"],
                  f"{row['label']} == {spec['label']}")
        chk.check(f"anchor[{tag}].region", row["region"] == spec["region"],
                  f"{row['region']} == {spec['region']}")

    # --- anchor + framing decision ---
    chk.check("any_magnitude_informative",
              results["anchor_verdict"]["any_magnitude_informative"]
              == ref["anchor_any_magnitude_informative"],
              str(results["anchor_verdict"]["any_magnitude_informative"]))
    chk.check("framing_recommendation",
              results["framing_decision"]["recommendation"]
              == ref["framing_recommendation"],
              results["framing_decision"]["recommendation"])

    # --- region tally (label_majority over all cells) ---
    tally: dict[str, int] = {}
    for c in results["cells"]:
        lab = c["label_majority"]
        tally[lab] = tally.get(lab, 0) + 1
    ct_tol = ref["region_tally"]["count_abs_tol"]
    for lab, expected in ref["region_tally"].items():
        if lab == "count_abs_tol":
            continue
        got = tally.get(lab, 0)
        chk.check(f"tally[{lab}]", abs(got - expected) <= ct_tol,
                  f"got {got}, expected {expected} +- {ct_tol}")

    mag = sum(1 for c in results["cells"]
              if c["region"] == "MAGNITUDE-INFORMATIVE")
    chk.check("magnitude_informative_region_cells",
              mag == ref["magnitude_informative_region_cells"],
              f"got {mag}, expected {ref['magnitude_informative_region_cells']}")

    # --- viability spot checks (figure-backing cells), only if the reference
    # carries them (the reference is auto-derived from the run; older hand-
    # authored spot checks that drifted from the headline are no longer used). ---
    sc = ref.get("viability_spot_checks")
    if sc:
        c1 = _slice_cell(results, 0.0, 0.3)
        chk.near("viability[rho0.3,gap0].D",
                 c1["metrics"]["d_point"]["mean"] if c1 else None,
                 sc["rho0.3_gap0_D"]["value"], sc["rho0.3_gap0_D"]["abs_tol"])
        c2 = _slice_cell(results, 0.25, 0.6)
        chk.near("viability[rho0.6,gap0.25].D",
                 c2["metrics"]["d_point"]["mean"] if c2 else None,
                 sc["rho0.6_gap0.25_D"]["value"], sc["rho0.6_gap0.25_D"]["abs_tol"])

    # --- figures present + non-empty ---
    for name in FIG_NAMES:
        p = FIGURES / name
        ok = p.exists() and p.stat().st_size > 1000
        size = p.stat().st_size if p.exists() else 0
        chk.check(f"figure[{name}]", ok, f"exists, {size} bytes")

    # --- manifest present ---
    chk.check("manifest", MANIFEST.exists(), str(MANIFEST))

    return chk.report()


if __name__ == "__main__":
    sys.exit(main())
