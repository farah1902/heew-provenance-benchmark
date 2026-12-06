"""D43: the NB4 series universe per fold, its presence in each version, and the E^del split counts.

Universe per fold and variable (D43): the buildings with at least one positive valid raw reading (v = 1, > 0) in the
fold's training years. It is the same for every version. A comparison uses the universe series present in every
compared version (at least one usable training target: V0 not -1 / NaN; V1-V3 status PRESENT). Since D47, V1-V3 keep
the valid raw readings of code 4 cells, so the EX buildings of the universe are present in V1-V3 and absent from V0.
Aggregates: the guide's list (§8); V1 and V3 use the D20 fold rule (>= 50 % of training hours present).
Also: the guide's 89-91 / 45 / 46 counts against the published and raw files, and E^del-col (EX columns) and
E^del-cell (code 4 cells in columns that keep other readings) per evaluation year, with the cells whose raw reading is
0 and the EX columns that read 0 in the whole evaluation year (D47).
Run from the repo root: python -E -P -X utf8 tools/nb4_universe.py   (about 1 min)
Writes results/nb4_forecast/universe_counts.csv, universe_series.csv.gz, guide_count_check.csv,
edel_split_counts.csv and universe_summary.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from heew_io import BN, BN_ROWS, ENTITIES, YEAR, load_energy   # noqa: E402
from provenance import valid_raw                                # noqa: E402
import versions as vs                                           # noqa: E402

OUT = REPO / "results" / "nb4_forecast"
AGG = {"E": ["Total", "CN01", "CN02", "CN03", "CN04"], "C": ["Total", "CN01", "CN02", "CN03", "CN04"],
       "H": ["CN03", "Total"], "PV": ["CN03"]}
FOLDS = {"dev": (2014, 2016, 2017), **{str(y): (2014, y - 1, y) for y in range(2018, 2023)}}
VERS = ["V0", "V1", "V2", "V3"]
N_AGG = 5
raw = load_energy("raw")
pub = load_energy("published")

rows, series_rows, guide_rows, edel_rows = [], [], [], []
for k in AGG:
    rb = raw[k][BN_ROWS]
    pb = pub[k][BN_ROWS]
    v = valid_raw(rb)
    with np.errstate(invalid="ignore"):
        pos_raw = v & (rb > 0)
        pos_pub = (pb > 0)
    fl = np.load(REPO / "data" / "versions" / "flags" / f"{k}.npz")
    m, ex = fl["m"], fl["EX"]
    ok = {}
    for V in VERS:
        d = vs.load_version(V, k)
        x = np.asarray(d["value"], float)
        if V == "V0":
            ok[V] = ~np.isnan(x) & (x != -1)
        else:
            ok[V] = (d["status"] == vs.PRESENT) & ~np.isnan(x)
    # guide count check (whole period and the first fold's training years)
    for span, sel in (("2014-2022", np.ones_like(YEAR, bool)), ("2014-2016", (YEAR >= 2014) & (YEAR <= 2016))):
        guide_rows.append(dict(variable=k, years=span,
                               raw_valid_any=int((v & sel).any(1).sum()),
                               raw_positive_valid=int((pos_raw & sel).any(1).sum()),
                               published_not_minus1=int(((pb != -1) & ~np.isnan(pb) & sel).any(1).sum()),
                               published_positive=int((pos_pub & sel).any(1).sum()),
                               ex_columns=int(ex.sum())))
    ex_b = ex.astype(bool)
    del4 = (m == 4)
    for fold, (y0, y1, ye) in FOLDS.items():
        tr = (YEAR >= y0) & (YEAR <= y1)
        ev = YEAR == ye
        uni = (pos_raw & tr).any(1)
        pres = {V: (ok[V][N_AGG:] & tr).any(1) & uni for V in VERS}
        rows.append(dict(fold=fold, train_years=f"{y0}-{y1}", eval_year=ye, variable=k, level="building",
                         universe=int(uni.sum()), ex_in_universe=int((uni & ex_b).sum()),
                         **{f"present_{V}": int(pres[V].sum()) for V in VERS},
                         common_V0_V1=int((pres["V0"] & pres["V1"]).sum()),
                         common_V0_V1_V2=int((pres["V0"] & pres["V1"] & pres["V2"]).sum()),
                         common_V0_V1_V2_V3=int(np.logical_and.reduce([pres[V] for V in VERS]).sum()),
                         common_V1_V2=int((pres["V1"] & pres["V2"]).sum()),
                         ex_present_V0=int((pres["V0"] & ex_b).sum()), ex_present_V1=int((pres["V1"] & ex_b).sum()),
                         ex_present_V2=int((pres["V2"] & ex_b).sum()), ex_present_V3=int((pres["V3"] & ex_b).sum())))
        for i in np.flatnonzero(uni):
            series_rows.append(dict(fold=fold, variable=k, level="building", series=BN[i], ex=bool(ex_b[i]),
                                    **{f"in_{V}": bool(pres[V][i]) for V in VERS}))
        # aggregates
        names = AGG[k]
        idx = [ENTITIES.index(a) for a in names]
        n_tr = int(tr.sum())
        apres = {}
        for V in VERS:
            cnt = ok[V][idx][:, tr].sum(1)
            apres[V] = (cnt >= 0.5 * n_tr) if V in ("V1", "V3") else (cnt > 0)
        rows.append(dict(fold=fold, train_years=f"{y0}-{y1}", eval_year=ye, variable=k, level="aggregate",
                         universe=len(names), ex_in_universe=0,
                         **{f"present_{V}": int(apres[V].sum()) for V in VERS},
                         common_V0_V1=int((apres["V0"] & apres["V1"]).sum()),
                         common_V0_V1_V2=int((apres["V0"] & apres["V1"] & apres["V2"]).sum()),
                         common_V0_V1_V2_V3=int(np.logical_and.reduce([apres[V] for V in VERS]).sum()),
                         common_V1_V2=int((apres["V1"] & apres["V2"]).sum())))
        for j, a in enumerate(names):
            series_rows.append(dict(fold=fold, variable=k, level="aggregate", series=a, ex=False,
                                    **{f"in_{V}": bool(apres[V][j]) for V in VERS}))
        # E^del split in the evaluation year (truth = valid raw reading)
        col = del4 & ev[None, :] & v & ex_b[:, None]
        cell = del4 & ev[None, :] & v & ~ex_b[:, None]
        edel_rows.append(dict(fold=fold, eval_year=ye, variable=k,
                              del_col_cells=int(col.sum()), del_col_buildings=int(col.any(1).sum()),
                              del_col_cells_in_universe=int((col & uni[:, None]).sum()),
                              del_col_buildings_in_universe=int((col & uni[:, None]).any(1).sum()),
                              del_col_cells_in_universe_zero=int((col & uni[:, None] & (rb == 0)).sum()),
                              del_col_buildings_in_universe_all_zero=int(
                                  ((col & uni[:, None]).any(1) & ~(col & uni[:, None] & (rb != 0)).any(1)).sum()),
                              del_col_max_in_universe=float(np.nanmax(np.where(col & uni[:, None], rb, np.nan)))
                              if (col & uni[:, None]).any() else np.nan,
                              del_cell_cells=int(cell.sum()), del_cell_buildings=int(cell.any(1).sum()),
                              del_cell_in_universe=int((cell & uni[:, None]).sum()),
                              del_cell_buildings_in_universe=int((cell & uni[:, None]).any(1).sum()),
                              del_cell_in_universe_zero=int((cell & uni[:, None] & (rb == 0)).sum()),
                              **{f"ex_columns_with_value_{V}": int((ok[V][N_AGG:][ex_b] & ev).any(1).sum())
                                 for V in VERS}))

U = pd.DataFrame(rows)
U.to_csv(OUT / "universe_counts.csv", index=False)
pd.DataFrame(series_rows).to_csv(OUT / "universe_series.csv.gz", index=False,
                                    compression={"method": "gzip", "mtime": 0})   # same bytes on re-run
GC = pd.DataFrame(guide_rows)
GC.to_csv(OUT / "guide_count_check.csv", index=False)
ED = pd.DataFrame(edel_rows)
ED.to_csv(OUT / "edel_split_counts.csv", index=False)
checks = dict(
    ex_absent_from_V0=bool((ED.ex_columns_with_value_V0 == 0).all()),                  # D47
    ex_in_universe_present_in_V1_V2_V3=bool(all(
        (U.query("level == 'building'")[f"ex_present_{V}"] == U.query("level == 'building'").ex_in_universe).all()
        for V in ("V1", "V2", "V3"))),
    universe_contains_present=bool((U[[f"present_{V}" for V in VERS]].max(1) <= U.universe).all()),
)
summary = dict(definition="D43: buildings with a positive valid raw reading in the fold's training years; same for "
                          "every version; comparisons use the series present in all compared versions; D47: EX "
                          "buildings present in V1-V3 (code 4 readings kept), absent from V0",
               aggregate_rule="V1 and V3: the D20 fold rule (>= 50 % of training hours present); V0 and V2: any",
               checks=checks)
(OUT / "universe_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
pd.set_option("display.width", 200)
print(U.to_string(index=False))
print(GC.to_string(index=False))
print(ED.to_string(index=False))
print(checks)
