"""Generate notebooks/NB2_versions.ipynb (NB2: data versions V0-V3 and HEEW-R). Edit this file, never the notebook.

Part 1 (this version): campus-wide gap and boundary-hour flags (D15) and the drop check. V0-V3 are built after the
author has reviewed part 1.

Run (from the repository root):
  python -E -P -X utf8 tools/make_nb2_versions.py
  python -E -P -X utf8 -m jupyter nbconvert --to notebook --execute --inplace notebooks/NB2_versions.ipynb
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

Guide §7 (versions), §6 Eq. 2 and Eq. 3b (truth set, flag B), D15, D16.

**Part 1 (this run):** campus-wide gap hours G and boundary hours B (D15), and a drop check that adds no rule.
**Stop:** V0–V3 are built only after the author has reviewed part 1.

**Inputs:** `data/raw/HEEW-20250912/` (archive SHA-256 `6e206eec…2726`); `results/nb1_provenance/` (codes, φ).
**Outputs:** `results/nb2_versions/` — `campus_gap_flags.npz`, `gap_episodes.csv`, `gap_boundary_hours.csv`,
`drop_check.csv`, `summary_part1.json`.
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
## 3. Summary of part 1 — **stop here for the author's review** (V0–V3 not built yet)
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

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3",
                                                                "language": "python"}})
path = REPO / "notebooks" / "NB2_versions.ipynb"
nbf.write(nb, path)
print("wrote", path.relative_to(REPO), len(cells), "cells")
