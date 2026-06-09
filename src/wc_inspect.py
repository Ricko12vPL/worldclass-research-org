"""Read-only inspection of the simulation results JSON for the report.

Prints the D* values, the anchor verdict, the framing recommendation, the
cross-seed variance of D at the anchors (gate-(d) evidence), and the viability
map summary. SYNTHETIC results only; reads the committed JSON, no recompute.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "notebooks" / "wc_simulation_results.json"


def _f(v, nd=3):
    if v is None:
        return "None"
    if isinstance(v, str):
        return v
    return f"{v:.{nd}f}"


def main() -> int:
    with RESULTS.open(encoding="utf-8") as fh:
        r = json.load(fh)

    print("== RUN ==")
    print(f"cells={r['n_cells']} seeds={r['seeds']} r_mc={r['r_mc']} "
          f"b_boot={r['b_bootstrap']} elapsed={r['elapsed_seconds']:.0f}s")

    print("\n== D* (frozen, deterministic; M-g) ==")
    for k, v in r["d_star"].items():
        print(f"  {k}: D*={_f(v['d_star'],4)} naive={_f(v['reference_naive_lead'])} "
              f"floor={_f(v['corrected_lead_floor'])} drift={v['constancy_drift']}")

    print("\n== ANCHOR VERDICT (real-leaderboard surrogate; headline = ORACLE arm) ==")
    for row in r["anchor_verdict"]["rows"]:
        print(f"  {row['tag']:16s} N={row['n_models']} rho={row['rho_high']} "
              f"K={row['k_items']} d/s={row['delta_over_sigma']} | "
              f"D_oracle={_f(row['d_point_mean'])} "
              f"undef={_f(row.get('undefined_rate_mean'),2)} "
              f"collapse={_f(row.get('contrast_collapse_rate_mean'),2)} "
              f"wd={_f(row['well_defined_rate_mean'],2)} "
              f"kpost={_f(row['kappa_post_mean'],1)} "
              f"psel={_f(row['p_sel_mean'],2)} [{row['label']}] -> {row['region']}")
        # A1/A3 separation: oracle (true+correct) vs matched/misspec (estimated).
        print(f"  {'':16s}   intrinsicness: D_oracle={_f(row['d_point_mean'])} "
              f"D_matched={_f(row.get('d_point_matched_mean'))} "
              f"D_misspec={_f(row.get('d_point_misspec_mean'))} "
              f"(matched/misspec finite-D is a SHRINKAGE artifact; oracle is the truth)")

    print(f"\n  any_magnitude_informative = {r['anchor_verdict']['any_magnitude_informative']}")

    print("\n== FRAMING DECISION ==")
    fd = r["framing_decision"]
    print(f"  RECOMMENDATION: {fd['recommendation']}")
    print(f"  {fd['rationale']}")

    # Cross-seed variance of D at the anchors (gate-(d) stability evidence).
    print("\n== CROSS-SEED STABILITY (gate d: >=5 seeds) ==")
    for c in r["cells"]:
        if str(c.get("tag", "")).startswith(("ANCHOR", "STRESS")):
            dm = c["metrics"]["d_point"]
            raw = c.get("raw_seed_d_point", [])
            print(f"  {c['tag']:16s} seeds_n={c['seeds_n']} "
                  f"D_mean={_f(dm['mean'])} D_std={_f(dm['std'],4)} "
                  f"D_min={_f(dm['min'])} D_max={_f(dm['max'])} raw={raw}")

    # Region tally over the whole grid.
    print("\n== VIABILITY MAP (region tally over all cells) ==")
    tally = {}
    for c in r["cells"]:
        lab = c["label_majority"]
        tally[lab] = tally.get(lab, 0) + 1
    for lab, n in sorted(tally.items()):
        print(f"  {lab:24s}: {n}")
    mag = [c for c in r["cells"] if c["region"] == "MAGNITUDE-INFORMATIVE"]
    print(f"\n  MAGNITUDE-INFORMATIVE cells: {len(mag)} / {len(r['cells'])}")
    for c in mag[:20]:
        print(f"    d/s={c['delta_over_sigma']} N={c['n_models']} rho={c['rho_high']} "
              f"K={c['k_items']} inf={_f(c['metrics']['informative_rate']['mean'],2)} "
              f"D={_f(c['metrics']['d_point']['mean'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
