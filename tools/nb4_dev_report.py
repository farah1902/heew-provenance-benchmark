"""Scores of the NB4 development-fold loop (tools/nb4_dev_run.py) on 2017: SELECTION YEAR, NOT OUT-OF-SAMPLE.

Evaluation sets (guide §7, Eq. 7; D30, D34, D43), cells of 2017:
  buildings  E_all: published value present and not -1, truth published; E_meas: M = 1, truth raw; E_rep: code 3
             minus R5, truth raw; E_del_cell: code 4 in non-EX columns, truth raw (every version); E_del_col: code 4
             in EX columns, truth raw (V1- and V2-trained models; since D47 V1-V3 hold these series; V0 has none:
             reported as a coverage result, "no series, not forecastable", with its cell and building counts).
  aggregates E_all: published aggregate present and not -1; E_meas: Magg = 1; E_rep: the aggregate E^rep hours (D30);
             truth for E_meas and E_rep: the sum of the non-EX members' valid raw values.
Metric: MASE with the guide's scale (mean |r_t - r_{t-168}| over M = 1 (aggregates: Magg = 1) pairs in 2014-2016);
PV: nMAE on daytime cells (D35) divided by the series' p99 of M = 1 (Magg) truth in 2014-2016. EX columns have no
M = 1 cell: their scale (and PV p99) uses the column's valid raw readings in 2014-2016 instead (D47 e).
Per (model, variable, level, horizon, version, seed, set) on the series present in every compared version (scope
"V0V1V2"; aggregates also "V0V2", the D26 comparison when V1 lacks an aggregate; buildings also "V1V2", the scope of
E_del_col): median over series (headline),
series mean, leave-one-series-out range of the mean, pooled scaled error (cell mean of |e| / scale), series, cells.
LightGBM: per seed, then the mean and s.d. over seeds 0-2.
Outputs (results/nb4_forecast/dev/): scores_seed.csv, scores.csv, per_series.csv.gz, selected.csv, runtime.csv,
coverage_V0_E_del_col.csv (D47), summary.json.
Run from the repo root: python -E -P -X utf8 tools/nb4_dev_report.py   (about 2 min)
"""
import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from heew_io import BN, BN_ROWS, ENTITIES, GRID, YEAR, load_energy   # noqa: E402
from provenance import valid_raw                                      # noqa: E402
import forecast as fc                                                 # noqa: E402
import versions as vs                                                 # noqa: E402

DEV = REPO / "results" / "nb4_forecast" / "dev"
RUNS = DEV / "runs"
PRED = REPO / "data" / "interim" / "nb4_dev" / "pred"
TRAIN = (YEAR >= 2014) & (YEAR <= 2016)
VAL = YEAR == 2017
SETS = ["E_all", "E_meas", "E_rep", "E_del_cell", "E_del_col"]
AGG = {"E": ["Total", "CN01", "CN02", "CN03", "CN04"], "C": ["Total", "CN01", "CN02", "CN03", "CN04"],
       "H": ["CN03", "Total"], "PV": ["CN03"]}
RAW, PUB = load_energy("raw"), load_energy("published")
HR = vs.load_version("flags", "hourly")
GBC = HR["G"] | HR["B"] | HR["C"]
pvd = pd.read_csv(REPO / "results" / "nb3_injection" / "pv_daytime.csv")
DAY = set(zip(pvd.month[pvd.daytime], pvd.hour[pvd.daytime]))
DAYTIME = np.array([(m, h) in DAY for m, h in zip(GRID.month, GRID.hour)])


def eval_sets(k: str, level: str) -> dict:
    """{name -> row index}, sets {set: (n, 8760) bool}, truth {set: (n, 8760)}, scale (n,), p99 (n,)."""
    fl = vs.load_version("flags", k)
    m, M, ex, ni = fl["m"], fl["M"], fl["EX"].astype(bool), fl["NI"]
    raw_b = RAW[k][BN_ROWS]
    pub = vs.load_version("V0", k)["value"]
    r5 = vs.load_version("V2", k)["r5_outlier"]
    if level == "building":
        names = list(BN)
        v = valid_raw(raw_b)
        pb = pub[vs.N_AGG:]
        sets = {"E_all": ~np.isnan(pb) & (pb != -1), "E_meas": M, "E_rep": vs.rep_cells(m, r5),
                "E_del_cell": (m == 4) & v & ~ex[:, None], "E_del_col": (m == 4) & v & ex[:, None]}
        truth = {"E_all": pb, "E_meas": raw_b, "E_rep": raw_b, "E_del_cell": raw_b, "E_del_col": raw_b}
        ok_scale, base = M.copy(), raw_b
        ok_scale[ex] = v[ex]                                   # D47 e: EX columns have no M = 1 cell
    else:
        names = AGG[k]
        idx = [vs.AGGS.index(a) for a in names]
        v = valid_raw(raw_b)
        tsum = np.zeros((len(idx), raw_b.shape[1]))
        for j, a in enumerate(names):
            rows = vs.aggregate_rows(a, ex)
            tsum[j] = np.where(v[rows], raw_b[rows], 0.0).sum(0)
        pa = pub[idx]
        rep = vs.rep_aggregate_hours(M, vs.rep_cells(m, r5), ni, ex, GBC)[idx]
        empty = np.zeros_like(rep)
        sets = {"E_all": ~np.isnan(pa) & (pa != -1), "E_meas": fl["Magg"][idx], "E_rep": rep,
                "E_del_cell": empty, "E_del_col": empty}
        truth = {"E_all": pa, "E_meas": tsum, "E_rep": tsum, "E_del_cell": tsum, "E_del_col": tsum}
        ok_scale, base = fl["Magg"][idx], tsum
    scale = fc.weekly_scale(base, ok_scale, TRAIN)
    assert level == "aggregate" or not (M[ex] & TRAIN[None, :]).any()
    with np.errstate(invalid="ignore"):
        p99 = np.array([np.nanpercentile(np.where(ok_scale[i] & TRAIN, base[i], np.nan), 99)
                        if (ok_scale[i] & TRAIN).any() else np.nan for i in range(len(names))])
    if k == "PV":
        sets = {s: c & DAYTIME[None, :] for s, c in sets.items()}
    return dict(row={n: i for i, n in enumerate(names)}, sets={s: c[:, VAL] for s, c in sets.items()},
                truth={s: np.asarray(t, float)[:, VAL] for s, t in truth.items()}, scale=scale, p99=p99)


def per_series(pred, E, rows, k):
    """{set: (per-series metric (n,), cells (n,), abs-error sum / denominator (n,))} for prediction rows."""
    den = E["p99"][rows] if k == "PV" else E["scale"][rows]
    out = {}
    for s in SETS:
        c = E["sets"][s][rows] & np.isfinite(pred) & np.isfinite(E["truth"][s][rows]) & np.isfinite(den)[:, None]
        e = np.where(c, np.abs(np.nan_to_num(pred) - np.nan_to_num(E["truth"][s][rows])), 0.0)
        n = c.sum(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            out[s] = (np.where(n > 0, e.sum(1) / np.maximum(n, 1) / den, np.nan), n, e.sum(1) / den)
    return out


def summarise(vals, cells, esum):
    ok = np.isfinite(vals)
    lo, hi = fc.loo_range(vals[ok])
    nc = int(cells[ok].sum())
    return dict(series=int(ok.sum()), cells=nc, median=float(np.median(vals[ok])) if ok.any() else np.nan,
                mean=float(vals[ok].mean()) if ok.any() else np.nan, loo_min=lo, loo_max=hi,
                pooled=float(esum[ok].sum() / nc) if nc else np.nan)


units = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RUNS.glob("*.json"))]
units = [u for u in units if not u["settings"].get("quick")]
assert all(u.get("test_years_used", []) == [] for u in units if u.get("n_series"))
preds = []                                   # (model, k, level, hz, V, seed, names, file)
for u in units:
    s = u["settings"]
    if not u.get("n_series"):
        continue
    fam, k, lvl, hz, V = s["family"], s["variable"], s["level"], s["horizon"], s["version"]
    if fam == "naive":
        for mdl in fc.NAIVE:
            preds.append((mdl, k, lvl, hz, V, 0, f"{mdl}_{k}_{lvl}_{hz}_{V}"))
    elif fam == "ridge":
        preds.append(("ridge", k, lvl, hz, V, 0, f"ridge_{k}_{lvl}_{hz}_{V}"))
    else:
        for r in u["refits"]:
            preds.append(("lgbm", k, lvl, hz, V, r["seed"], f"lgbm_{k}_{lvl}_{hz}_{V}_s{r['seed']}"))
P = pd.DataFrame(preds, columns=["model", "variable", "level", "horizon", "version", "seed", "file"])

rows_seed, rows_ser = [], []
for (k, lvl), g in P.groupby(["variable", "level"]):
    E = eval_sets(k, lvl)
    for (mdl, hz), gg in g.groupby(["model", "horizon"]):
        loaded = {}
        for _, r in gg.iterrows():
            z = np.load(PRED / f"{r.file}.npz")
            loaded[(r.version, r.seed)] = ([str(x) for x in z["names"]], z["pred"].astype(float))
        have = {V: set(n) for (V, s), (n, _) in loaded.items()}
        scopes = {"V0V1V2": set.intersection(*[have.get(V, set()) for V in ("V0", "V1", "V2")])}
        if lvl == "aggregate":
            scopes["V0V2"] = set.intersection(*[have.get(V, set()) for V in ("V0", "V2")])
        else:
            scopes["V1V2"] = set.intersection(*[have.get(V, set()) for V in ("V1", "V2")])      # E_del_col (D47)
        for (V, seed), (names, pr) in loaded.items():
            for sc, keep in scopes.items():
                if V not in sc:
                    continue
                sel = [i for i, n in enumerate(names) if n in keep]
                if not sel:
                    continue
                rows = np.array([E["row"][names[i]] for i in sel])
                res = per_series(pr[sel], E, rows, k)
                for st, (vals, cells, esum) in res.items():
                    rows_seed.append(dict(model=mdl, variable=k, level=lvl, horizon=hz, version=V, seed=seed,
                                          scope=sc, set=st, metric="nMAE_daytime" if k == "PV" else "MASE",
                                          **summarise(vals, cells, esum)))
                    if sc == "V0V1V2" or (sc == "V1V2" and st == "E_del_col"):
                        rows_ser += [dict(model=mdl, variable=k, level=lvl, horizon=hz, version=V, seed=seed, scope=sc,
                                          set=st, series=names[i], value=vals[j], cells=int(cells[j]))
                                     for j, i in enumerate(sel) if np.isfinite(vals[j])]
SS = pd.DataFrame(rows_seed)
DEV.mkdir(parents=True, exist_ok=True)
SS.to_csv(DEV / "scores_seed.csv", index=False)
keys = ["model", "variable", "level", "horizon", "version", "scope", "set", "metric"]
S = SS.groupby(keys).agg(seeds=("seed", "nunique"), series=("series", "first"), cells=("cells", "first"),
                         median=("median", "mean"), median_sd=("median", "std"), mean=("mean", "mean"),
                         mean_sd=("mean", "std"), loo_min=("loo_min", "mean"), loo_max=("loo_max", "mean"),
                         pooled=("pooled", "mean")).reset_index()
S.to_csv(DEV / "scores.csv", index=False)
PS = pd.DataFrame(rows_ser)
PS = PS.groupby(["model", "variable", "level", "horizon", "version", "scope", "set", "series"]).agg(
    value=("value", "mean"), cells=("cells", "first"), seeds=("seed", "nunique")).reset_index()
PS.to_csv(DEV / "per_series.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})

sel_rows, rt_rows = [], []
for u in units:
    s = u["settings"]
    if not u.get("n_series"):
        continue
    base = dict(family=s["family"], variable=s["variable"], level=s["level"], horizon=s["horizon"],
                version=s["version"], n_series=u["n_series"], n_search=u.get("n_search"))
    rt_rows.append(dict(base, runtime_s=u["runtime_s"],
                        search_s=sum(x["runtime_s"] for x in u.get("search", [])) if s["family"] == "lgbm" else None,
                        refit_s=sum(x["runtime_s"] for x in u.get("refits", [])) if s["family"] == "lgbm" else None))
    if s["family"] == "ridge":
        sel_rows.append(dict(base, selected=u["selected"], selected_value=u["selected_alpha"],
                             own_val_MASE=u["own_val_MASE_all"], at_grid_edge=u["selected_at_grid_edge"]))
    elif s["family"] == "lgbm":
        it = [r["best_iteration"] for r in u["refits"]]
        sel_rows.append(dict(base, selected=u["selected"], selected_value=json.dumps(u["configs"][u["selected"]]),
                             own_val_MASE=float(np.mean([r["own_val_MASE"] for r in u["refits"]])),
                             best_iterations=json.dumps(it),
                             search_best_iterations=json.dumps([x["best_iteration"] for x in u["search"]]),
                             refits_at_round_cap=int(sum(r["at_round_cap"] for r in u["refits"]))))
SEL = pd.DataFrame(sel_rows)
if len(SEL):
    same = SEL.groupby(["family", "variable", "level", "horizon"]).selected.nunique().rename("versions_differ")
    SEL = SEL.merge((same > 1).reset_index(), on=["family", "variable", "level", "horizon"])
    SEL["same_across_versions"] = ~SEL.versions_differ
    SEL = SEL.drop(columns="versions_differ")
SEL.to_csv(DEV / "selected.csv", index=False)
RT = pd.DataFrame(rt_rows)
RT.to_csv(DEV / "runtime.csv", index=False)
fam_h = (RT.groupby("family").runtime_s.sum() / 3600).round(3).to_dict()
# D47: V0 has no EX series: E_del_col for V0-trained models is a coverage result (dev fold, universe buildings)
EDC = pd.read_csv(REPO / "results" / "nb4_forecast" / "edel_split_counts.csv").query("fold == 'dev'")
COV = pd.DataFrame([dict(version="V0", variable=r.variable, level="building", set="E_del_col", eval_year=2017,
                         status="no series, not forecastable", cells=int(r.del_col_cells_in_universe),
                         buildings=int(r.del_col_buildings_in_universe)) for r in EDC.itertuples()])
COV.to_csv(DEV / "coverage_V0_E_del_col.csv", index=False)
dc = SS[(SS.set == "E_del_col") & (SS.scope == "V1V2")]
summary = dict(tool="tools/nb4_dev_report.py", label="2017 = selection year, not out-of-sample", fold="dev",
               python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
               units=len(units), units_with_series=int(sum(1 for u in units if u.get("n_series"))),
               runtime_h_per_family=fam_h,
               backend=sorted({u.get("backend") for u in units if u.get("backend")}),
               package_versions=[u.get("versions") for u in units if u.get("versions")][-1:],
               checks=dict(no_test_year_used=all(u.get("test_years_used", []) == [] for u in units),
                           E_del_col_not_scored_for_V0=bool(not (SS[(SS.set == "E_del_col") & (SS.version == "V0")]
                                                                .series > 0).any()),
                           E_del_col_cells_V1V2_match_universe_counts=bool(all(
                               dc[(dc.variable == r.variable) & (dc.series > 0)].cells.isin(
                                   [r.del_col_cells_in_universe]).all() for r in EDC.itertuples()))),
               V0_E_del_col_coverage=COV.to_dict("records"))
(DEV / "summary.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
print(json.dumps(summary, indent=1, default=str))
