"""Generate notebooks/NB2_versions.ipynb (NB2: data versions V0-V3 and HEEW-R). Edit this file, never the notebook.

Part 1: campus-wide gap and boundary-hour flags (D15) and the drop check (reviewed by the author 2026-12-05).
Part 2: campus-dip flag C (D17), data versions V0-V3 and HEEW-R (guide §7, R1-R8; D18), unit tests, count tables.

Run (from the repository root; part 2 takes about 18 min, mostly S-H-ESD for V3):
  python -E -P -X utf8 tools/make_nb2_versions.py
  python -E -P -X utf8 -m jupyter nbconvert --to notebook --execute --inplace notebooks/NB2_versions.ipynb --ExecutePreprocessor.timeout=3600
Rebuild check from the archive (gate): python -E -P -X utf8 tools/rebuild_versions.py
"""
from pathlib import Path

import nbformat as nbf

REPO = Path(__file__).resolve().parents[1]
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip("\n")))


md(r"""
# NB2 — Data versions V0–V3 and HEEW-R

Guide §7 (versions, R1–R8), §6 Eq. 2, 3b and 3c (truth set, flags B and C), D15, D17, D18.

**Part 1:** campus-wide gap hours G and boundary hours B (D15), and a drop check that adds no rule.
**Part 2:** campus-dip hours C (D17), the data versions V0–V3 with HEEW-R (V2), unit tests of R1–R8, count tables.

**Inputs:** `data/raw/HEEW-20250912/` (archive SHA-256 `6e206eec…2726`); `results/nb1_provenance/` (codes, Z, φ:
used only as checks, every flag is rebuilt from the archive).
**Outputs:** `results/nb2_versions/` — part 1: `campus_gap_flags.npz`, `gap_episodes.csv`, `gap_boundary_hours.csv`,
`drop_check.csv`, `summary_part1.json`; part 2: `c_hours.csv`, `versions_counts_buildings.csv`,
`versions_counts_aggregates.csv`, `versions_counts_weather.csv`, `r5_outliers.csv`, `v3_removals.csv`,
`unit_tests.txt`, `versions_manifest.json`, `summary.json`. Version files: `data/versions/` (git-ignored, rebuilt
from the archive; content hashes in the manifest).
""")

code(r"""
import json, platform, sys, time
from pathlib import Path
import numpy as np, pandas as pd

REPO = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "CLAUDE.md").exists())
sys.path.insert(0, str(REPO / "src"))
from heew_io import load_energy, BN, IDX, BN_ROWS, GRID, NT, ARCHIVE_SHA256, runs_of
from provenance import campus_gap_flags, valid_raw

OUT = REPO / "results" / "nb2_versions"; OUT.mkdir(parents=True, exist_ok=True)
T0 = time.time(); CHECKS = {}
J5 = json.loads((REPO / "results" / "audit" / "out" / "sec5.json").read_text(encoding="utf-8"))
RAW = load_energy("raw"); PUB = load_energy("published")
codes = np.load(REPO / "results" / "nb1_provenance" / "provenance_codes.npz")
phiE = np.load(REPO / "results" / "nb1_provenance" / "phi_hourly.npz")["Total|E"]
rE = RAW["E"][BN_ROWS]
pd.set_option("display.width", 200)
print("loaded in", round(time.time() - T0), "s")
""")

md(r"""
## 1. Campus-wide gap hours G and boundary hours B (guide Eq. 3b, D15)
- **Gap hour G:** at least 50 % of the *active* buildings are raw-missing (empty or ≤ −0.01) in Electricity.
- **Active building:** the hour lies between the building's first and last valid raw Electricity reading
  (−0.01 < r < 10⁷).
- **Boundary hour B:** within ±1 h of a gap hour and not itself a gap hour.

The counts are recomputed with two other definitions of *active*: buildings whose published value is not a
placeholder (codes 0–4), and all 147 buildings.
""")

code(r"""
F = campus_gap_flags(rE); F.index = GRID
G, B = F.G.values, F.B.values
np.savez_compressed(OUT / "campus_gap_flags.npz", G=G, B=B, n_active=F.n_active.values.astype(np.int16),
                    n_missing=F.n_missing.values.astype(np.int16))
sens = {"raw span (used)": (int(G.sum()), int(B.sum()))}
for name, act in [("published not placeholder", ~np.isin(codes["E"], (5, 6))), ("all 147 buildings", np.ones_like(rE, bool))]:
    f2 = campus_gap_flags(rE, active=act); sens[name] = (int(f2.G.sum()), int(f2.B.sum()))
S = pd.DataFrame(sens, index=["gap hours G", "boundary hours B"]).T
st, ln = runs_of(G)
ep = []
for k, (a, n) in enumerate(zip(st, ln), 1):
    bh = [i for i in (a - 1, a + n) if 0 <= i < NT and B[i]]
    ep.append(dict(episode=f"G{k}", start=f"{GRID[a]:%Y-%m-%d %H:00}", end=f"{GRID[a + n - 1]:%Y-%m-%d %H:00}", hours=int(n),
                   n_active=int(F.n_active.iloc[a]), missing_min=int(F.n_missing.iloc[a:a + n].min()),
                   missing_max=int(F.n_missing.iloc[a:a + n].max()), region_phi_min_pct=round(100 * float(phiE[a:a + n].min()), 1),
                   B_hours="; ".join(f"{GRID[i]:%Y-%m-%d %H:00}" for i in bh), n_B=len(bh)))
EP = pd.DataFrame(ep); EP.to_csv(OUT / "gap_episodes.csv", index=False)
hrs = F[F.G | F.B].copy(); hrs.index.name = "time"
hrs["valid_raw_sum_kW"] = np.where(valid_raw(rE), rE, 0).sum(0)[F.G.values | F.B.values]
hrs["published_total_kW"] = PUB["E"][IDX["Total"]][F.G.values | F.B.values]
hrs.round(3).to_csv(OUT / "gap_boundary_hours.csv")
audit_hours = sorted(r["timestamp"] for r in J5["hours_E_share_gt_50pct"])
CHECKS["G_hours_equal_audit_phi_gt_50pct_hours"] = bool(sorted(f"{t:%Y-%m-%d %H:%M}" for t in GRID[G]) == audit_hours)
CHECKS["K1_is_one_G_episode_of_15h"] = bool(((EP.start == "2021-05-18 19:00") & (EP.hours == 15)).any())
CHECKS["counts_same_for_all_active_definitions"] = bool(S.nunique().max() == 1)
print(S); print(); print(f"G = {int(G.sum())} h in {len(EP)} episodes; B = {int(B.sum())} h"); print(CHECKS)
EP
""")

md(r"""
## 2. Drop check (information only; adds no rule)
Hours where the valid raw Electricity sum over all buildings (−1, codes and empty cells excluded; Eq. 1) is more
than 50 % below the same hour one week earlier, while fewer than 50 % of the active buildings are missing
(G = 0). The ten largest drops are shown with the hours before and after, the published Total and flag B.
""")

code(r"""
Ssum = np.where(valid_raw(rE), rE, 0).sum(0)
prev = np.r_[np.full(168, np.nan), Ssum[:-168]]
with np.errstate(divide="ignore", invalid="ignore"):
    drop = 1 - Ssum / prev
cond = (prev > 0) & (drop > 0.5) & ~G
D = pd.DataFrame(dict(valid_raw_sum_kW=Ssum, same_hour_week_before_kW=prev, drop_pct=100 * drop,
                      hour_before_kW=np.r_[np.nan, Ssum[:-1]], hour_after_kW=np.r_[Ssum[1:], np.nan],
                      published_total_kW=PUB["E"][IDX["Total"]], n_missing=F.n_missing.values,
                      n_active=F.n_active.values, B=B), index=GRID)[cond].sort_values("drop_pct", ascending=False)
D.index.name = "time"
D.round(1).to_csv(OUT / "drop_check.csv")
DROP = dict(n_hours=int(cond.sum()), n_B=int((cond & B).sum()), n_days=int(pd.Index(D.index.date).nunique()))
print(DROP)
D.head(10).round(1)
""")

md(r"""
## 3. Record of part 1 (reviewed by the author on 2026-12-05)
""")

code(r"""
S1 = dict(notebook="NB2_versions part 1", python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
          archive_sha256=ARCHIVE_SHA256, runtime_s=round(time.time() - T0, 1), checks=CHECKS,
          gap_hours=int(G.sum()), boundary_hours=int(B.sum()), episodes=EP.to_dict("records"),
          active_definition_sensitivity={k: dict(G=v[0], B=v[1]) for k, v in sens.items()},
          drop_check=dict(**DROP, top10=D.head(10).round(1).reset_index().astype({"time": str}).to_dict("records")))
(OUT / "summary_part1.json").write_text(json.dumps(S1, indent=1, default=float), encoding="utf-8")
assert all(CHECKS.values()), CHECKS
print("part 1 done; checks:", CHECKS)
""")

md(r"""
## 4. Campus-dip hours C (guide Eq. 3c, D17)
$S_t$ = valid raw Electricity sum over the buildings (Eq. 1). Hour t gets **C** when (a) $S_t < 0.5\,S_{t-168}$ and
(b) $S_t < 0.5\max(S_{t-1}, S_{t+1})$, and $B_t = 0$. C hours are *questionable* (a recording artefact or a real
outage), never "wrong". Evidence (not a gate): for each C hour, the share of active buildings whose own valid reading
is more than 50 % below their own reading at the same hour one week earlier.
""")

code(r"""
from provenance import campus_dip_flags, active_span
DC = campus_dip_flags(rE, B); DC.index = GRID
Cf = DC.C.values
v_ = valid_raw(rE); act_ = active_span(rE)
rows = []
for t in np.flatnonzero(Cf):
    cmp_ = act_[:, t] & v_[:, t] & v_[:, t - 168] & (rE[:, t - 168] > 0)
    drp = cmp_ & (rE[:, t] < 0.5 * rE[:, t - 168])
    na = int(act_[:, t].sum())
    rows.append(dict(time=f"{GRID[t]:%Y-%m-%d %H:00}", valid_sum_kW=DC.valid_sum.iloc[t],
                     week_before_kW=DC.week_before.iloc[t], hour_before_kW=DC.hour_before.iloc[t],
                     hour_after_kW=DC.hour_after.iloc[t],
                     drop_vs_week_pct=100 * (1 - DC.valid_sum.iloc[t] / DC.week_before.iloc[t]),
                     drop_vs_neighbours_pct=100 * (1 - DC.valid_sum.iloc[t] / np.fmax(DC.hour_before.iloc[t], DC.hour_after.iloc[t])),
                     G=bool(G[t]), n_active=na, n_missing=int(F.n_missing.iloc[t]), n_comparable=int(cmp_.sum()),
                     n_dropped=int(drp.sum()), dropped_share_of_active_pct=100 * drp.sum() / na if na else np.nan,
                     dropped_share_of_comparable_pct=100 * drp.sum() / cmp_.sum() if cmp_.sum() else np.nan,
                     published_total_kW=PUB["E"][IDX["Total"]][t]))
CH = pd.DataFrame(rows); CH.round(1).to_csv(OUT / "c_hours.csv", index=False)
CHECKS["C_and_B_disjoint"] = bool(not (Cf & B).any())
CHECKS["C_outside_G_are_drop_check_hours"] = bool(set(CH.time[~CH.G]) <= set(f"{t:%Y-%m-%d %H:00}" for t in D.index))
print(f"C = {int(Cf.sum())} h; of which G hours: {int((Cf & G).sum())}; outside G: {int((Cf & ~G).sum())}")
CH.round(1)
""")

md(r"""
## 5. Data versions V0–V3 and HEEW-R (guide §7; D15, D17, D18)
Built by `src/versions.py::build_all` from the archive files only (every flag is recomputed). Per cell and version:
status *present*, *missing*, *not installed* (NI, R2) or *filled by us* (S, V2 only). Version-independent flags:
code m, Z (Eq. 3, published values), NI, G, B, C and the truth indicator
M = 1[m = 0]·(1 − Z)·(1 − B)·(1 − C) (Eq. 2; Z counts for Electricity and PV only, a flag for Cooling and Heat).

| Version | Buildings | Aggregates (Total, CN01–CN04) |
|---|---|---|
| V0 | published, exactly | published, exactly |
| V1 | raw; NaN where v = 0, m = 4, or Z (E, PV); B and C cells keep their value | sum when every member is present or NI; missing otherwise and at B and C hours |
| V2 | raw with R1–R6 (code 4 NaN; Z, B, C cells kept and flagged; R6 fills gaps ≤ 3 h) | R7: sum of members with a value + completeness; missing at B and C hours |
| V3 | V1, then zero runs ≥ 24 h (all variables) and S-H-ESD outliers → NaN | as V1 (missing at B and C hours) |

Weather: V0 published; V1 and V3 raw; V2 rule R8.
""")

code(r"""
import versions as vs
from heew_io import load_weather, ENTITIES, NT
from provenance import zero_run_flags
T1 = time.time()
NB1Z = np.load(REPO / "results" / "nb1_provenance" / "zero_flags.npz")
R5_ROWS, V3_ROWS = [], []
def on_var(k, b):
    f = b["flags"]
    CHECKS[f"{k}_codes_equal_NB1"] = bool(np.array_equal(f["m"], codes[k]))
    CHECKS[f"{k}_Z_equals_NB1"] = bool(np.array_equal(f["Z"], np.unpackbits(NB1Z[k], axis=1)[:, :NT].astype(bool)))
    CHECKS[f"{k}_V0_equals_published"] = bool(np.array_equal(b["V0"]["value"], PUB[k], equal_nan=True))
    for V in ("V1", "V2", "V3"):
        sa = b[V]["status"][:vs.N_AGG]
        CHECKS[f"{k}_{V}_aggregates_missing_at_all_B_C_hours"] = bool(np.isin(sa[:, B | Cf], (vs.MISSING, vs.NI)).all())
    x2, s2 = b["V2"]["value"], b["V2"]["status"]
    tot = np.where(np.isin(s2[vs.N_AGG:], (vs.PRESENT, vs.SYNTH)), x2[vs.N_AGG:], 0).sum(0)
    ok = s2[0] == vs.PRESENT
    CHECKS[f"{k}_V2_Total_equals_sum_of_members"] = bool(np.allclose(x2[0, ok], tot[ok]))
    c = b["V2"]["completeness"]
    CHECKS[f"{k}_V2_completeness_in_0_1"] = bool(((c >= 0) & (c <= 1) | np.isnan(c)).all())
    CHECKS[f"{k}_no_value_at_NI_cells"] = bool(all(np.isnan(b[V]["value"][vs.N_AGG:][b[V]["status"][vs.N_AGG:] == vs.NI]).all()
                                                for V in ("V1", "V2", "V3")))
    r5, thr = b["V2"]["r5_outlier"], b["V2"]["r5_threshold"]
    for i, t in zip(*np.nonzero(r5)):
        R5_ROWS.append(dict(file=BN[i], variable=k, time=f"{GRID[t]:%Y-%m-%d %H:00}", raw=RAW[k][vs.N_AGG + i, t],
                            threshold=thr[i], code_m=int(f["m"][i, t]), published=PUB[k][vs.N_AGG + i, t]))
    rz, rs, M_ = b["V3"]["removed_zero"], b["V3"]["removed_shesd"], f["M"]
    V3_ROWS.append(dict(variable=k, removed_zero_run_cells=int(rz.sum()), removed_shesd_cells=int(rs.sum()),
                        removed_truth_cells_zero=int((rz & M_).sum()), removed_truth_cells_shesd=int((rs & M_).sum()),
                        buildings_with_shesd=int(rs.any(1).sum())))
    print(k, "checks done", round(time.time() - T1), "s", flush=True)

RW, PW = load_weather("raw"), load_weather("published")
OUTV = vs.build_all(RAW, PUB, RW, PW, vs.VERSIONS_DIR, on_var=on_var)
CHECKS["hourly_G_B_equal_part1"] = bool(np.array_equal(OUTV["hourly"].G.values, G) and np.array_equal(OUTV["hourly"].B.values, B))
CHECKS["hourly_C_equals_section4"] = bool(np.array_equal(OUTV["hourly"].C.values, Cf))
vs.write_manifest(OUT / "versions_manifest.json", OUTV["hashes"], ARCHIVE_SHA256,
                  dict(numpy=np.__version__, pandas=pd.__version__, shesd=vs.SHESD))
R5 = pd.DataFrame(R5_ROWS, columns=["file", "variable", "time", "raw", "threshold", "code_m", "published"])
R5.to_csv(OUT / "r5_outliers.csv", index=False)
V3R = pd.DataFrame(V3_ROWS); V3R.to_csv(OUT / "v3_removals.csv", index=False)
print("built in", round(time.time() - T1), "s;", sum(p.stat().st_size for p in vs.VERSIONS_DIR.rglob("*.npz")) // 2**20, "MB on disk")
print(R5.groupby("variable").size() if len(R5) else "R5: no cells"); V3R
""")

md(r"""
## 6. Unit tests of R1–R8, flags B and C, and the V3 cleaning (gate)
""")

code(r"""
import io, unittest
buf = io.StringIO()
suite = unittest.defaultTestLoader.discover(str(REPO / "tests"))
res = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
(OUT / "unit_tests.txt").write_text(buf.getvalue().replace(str(REPO), "<repo>"), encoding="utf-8")
CHECKS["unit_tests_pass"] = bool(res.wasSuccessful())
print(f"{res.testsRun} tests, failures {len(res.failures)}, errors {len(res.errors)}")
""")

md(r"""
## 7. Count tables per version × variable
**Buildings** (147 × 78,888 cells per variable): truth cells (M = 1 with a value in the version), missing, filled by
us (S), not installed (NI; in V0 the −1 cells), and cells flagged Z, B and C among the installed cells.
**Aggregates** (Total, CN01–CN04; 78,888 hours each): hours missing; V2 also hours with completeness < 1.
""")

code(r"""
CB = OUTV["counts_buildings"]; CA = OUTV["counts_aggregates"]
CB.to_csv(OUT / "versions_counts_buildings.csv", index=False); CA.to_csv(OUT / "versions_counts_aggregates.csv", index=False)
W = OUTV["weather"]
CW = pd.DataFrame([dict(version=V, column=c, missing=int((W[V]["status"][:, j] == vs.MISSING).sum()),
                        filled_by_us_S=int((W[V]["status"][:, j] == vs.SYNTH).sum()))
                   for V in vs.VERSIONS for j, c in enumerate(W[V]["columns"])])
CW.to_csv(OUT / "versions_counts_weather.csv", index=False)
CHECKS["truth_cells_same_in_V0_V1_V2"] = bool(CB.pivot(index="variable", columns="version", values="truth_M1")[["V0", "V1", "V2"]].nunique(axis=1).max() == 1)
print(CB.to_string(index=False)); print()
print(CA.pivot_table(index=["version", "variable"], columns="aggregate", values="hours_missing", sort=False)[vs.AGGS].to_string())
""")

md(r"""
## 8. Summary and gate
Gate (guide §17): unit tests of R1–R8 pass; every version is rebuilt from the archive hash
(`tools/rebuild_versions.py` parses the CSV files again and compares the content hashes with
`versions_manifest.json`); the data dictionary is updated.
""")

code(r"""
S2 = dict(notebook="NB2_versions", python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
          archive_sha256=ARCHIVE_SHA256, runtime_s=round(time.time() - T0, 1), checks=CHECKS,
          hours=dict(G=int(G.sum()), B=int(B.sum()), C=int(Cf.sum()), C_in_G=int((Cf & G).sum()), C_outside_G=int((Cf & ~G).sum())),
          shesd=vs.SHESD, r5_cells=int(len(R5)), v3_removals=V3R.to_dict("records"),
          counts_buildings=CB.to_dict("records"),
          aggregates_hours_missing=CA.pivot_table(index=["version", "variable"], columns="aggregate", values="hours_missing")
                                     .reset_index().to_dict("records"))
(OUT / "summary.json").write_text(json.dumps(S2, indent=1, default=float), encoding="utf-8")
assert all(CHECKS.values()), {k: v for k, v in CHECKS.items() if not v}
print("NB2 done;", len(CHECKS), "checks true; runtime", round(time.time() - T0), "s")
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3",
                                                                "language": "python"}})
path = REPO / "notebooks" / "NB2_versions.ipynb"
nbf.write(nb, path)
print("wrote", path.relative_to(REPO), len(cells), "cells")
