"""Scores of the NB4 development-fold loop (tools/nb4_dev_run.py) on 2017: SELECTION YEAR, NOT OUT-OF-SAMPLE.

Evaluation sets (guide §7, Eq. 7; D30, D34, D43, D47, D48), cells of 2017:
  buildings  E_all: published value present and not -1, truth published; E_meas: M = 1, truth raw; E_rep: code 3
             minus R5, truth raw; E_del_cell: code 4 in non-EX columns, truth raw (every version); E_del_col: code 4
             in EX columns, truth raw.
  aggregates E_all: published aggregate present and not -1; E_meas: Magg = 1; E_rep: the aggregate E^rep hours (D30);
             truth for E_meas and E_rep: the sum of the non-EX members' valid raw values.
Rows (D48): headline = MASE, median over series, all cells of the set; PV: the daytime nMAE (D35; divided by the
series' p99 of M = 1 (Magg) truth in 2014-2016). Secondary rows: Heat and Cooling, E_all, E_meas and E_rep on the
cells with truth > 0; PV, MASE on all cells (subset "all, includes night zeros"; D48 amended). E_del_col (D48): coverage first (coverage_E_del_col.csv: buildings and cells per version; V0: "no series,
not forecastable"); accuracy second, only on the cells with a positive raw reading, for V1- and V2-trained models
(scope "V1V2"), with the cell count; "no positive cells" where there is none (Cooling).
Scale: the guide's (mean |r_t - r_{t-168}| over M = 1 (aggregates: Magg = 1) pairs in 2014-2016). EX columns have no
M = 1 cell: their scale (and PV p99) uses the column's valid raw readings in 2014-2016 (D47 e). A series whose scale
is 0 (every training pair equal) or has no pair is left out of MASE and counted (D48; series_left_out.csv); so is a
series a unit left out because its own-version training scale is 0 (nb4_dev_run.py).
Per (model, variable, level, horizon, version, seed, set, subset) on the series present in every compared version
(scope "V0V1V2"; aggregates also "V0V2", the D26 comparison when V1 lacks an aggregate; E_del_col: "V1V2"): median over
series (headline), series mean, leave-one-series-out range of the mean, pooled scaled error (cell mean of |e| / scale),
series, cells, series left out for a zero scale. LightGBM: per seed, then the mean and s.d. over seeds 0-2.
Runtime: wall time (perf_counter). A LightGBM configuration or refit seed that took more than 10 times the same item's
median in the other versions, and over 600 s above it, is listed in runtime_outliers.csv; the per-family total is
given with and without that excess (one configuration's wall time spans a 5.1 h Windows standby on 2026-12-07;
System event log).
Outputs (results/nb4_forecast/dev/): scores_seed.csv, scores.csv, per_series.csv.gz, selected.csv, runtime.csv,
runtime_outliers.csv, coverage_E_del_col.csv, series_left_out.csv, summary.json, tables.md (the report as tables).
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


def row_specs(k: str) -> list:
    """(set, subset, metric, role) rows per variable (D48; PV labels amended: daytime nMAE is PV's headline)."""
    if k == "PV":
        spec = [(st, "daytime", "nMAE", "headline") for st in SETS[:4]]
        spec += [(st, "all, includes night zeros", "MASE", "secondary") for st in SETS[:4]]
    else:
        spec = [(st, "all", "MASE", "headline") for st in SETS[:4]]
    if k in ("C", "H"):
        spec += [(st, "truth>0", "MASE", "secondary") for st in ("E_all", "E_meas", "E_rep")]
    return spec + [("E_del_col", "truth>0", "MASE", "secondary")]             # D48: coverage is the headline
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
    sc_mean, sc_pairs = fc.weekly_scale_parts(base, ok_scale, TRAIN)
    status = fc.scale_status(sc_mean, sc_pairs)                                 # D48: zero / no_pairs left out
    scale = np.where(status == "ok", sc_mean, np.nan)
    assert level == "aggregate" or not (M[ex] & TRAIN[None, :]).any()
    with np.errstate(invalid="ignore"):
        p99 = np.array([np.nanpercentile(np.where(ok_scale[i] & TRAIN, base[i], np.nan), 99)
                        if (ok_scale[i] & TRAIN).any() else np.nan for i in range(len(names))])
    p99 = np.where(p99 > 0, p99, np.nan)
    return dict(row={n: i for i, n in enumerate(names)}, names=names, sets={s: c[:, VAL] for s, c in sets.items()},
                truth={s: np.asarray(t, float)[:, VAL] for s, t in truth.items()}, scale=scale, p99=p99,
                status=status, ex=ex if level == "building" else np.zeros(len(names), bool))


def per_series(pred, E, rows, k):
    """{(set, subset, metric, role): (per-series metric (n,), cells (n,), abs-error sum / denominator (n,), cells of
    the set before the subset (int))}."""
    out = {}
    for st, sub, met, role in row_specs(k):
        den = E["p99"][rows] if met == "nMAE" else E["scale"][rows]
        tr = E["truth"][st][rows]
        c = E["sets"][st][rows] & np.isfinite(pred) & np.isfinite(tr) & np.isfinite(den)[:, None]
        n_set = int(c.sum())
        if sub == "truth>0":
            with np.errstate(invalid="ignore"):
                c &= tr > 0
        elif sub == "daytime":
            c &= DAYTIME[VAL][None, :]
        e = np.where(c, np.abs(np.nan_to_num(pred) - np.nan_to_num(tr)), 0.0)
        n = c.sum(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            out[(st, sub, met, role)] = (np.where(n > 0, e.sum(1) / np.maximum(n, 1) / den, np.nan), n,
                                         e.sum(1) / den, n_set)
    return out


def summarise(vals, cells, esum, n_set, st, status):
    ok = np.isfinite(vals)
    lo, hi = fc.loo_range(vals[ok])
    nc = int(cells[ok].sum())
    flag = "scored" if nc else ("no positive cells" if st == "E_del_col" and n_set else "no cells")
    return dict(status=flag, series=int(ok.sum()), cells=nc,
                median=float(np.median(vals[ok])) if ok.any() else np.nan,
                mean=float(vals[ok].mean()) if ok.any() else np.nan, loo_min=lo, loo_max=hi,
                pooled=float(esum[ok].sum() / nc) if nc else np.nan,
                series_left_out_scale_zero=int((status == "zero").sum()),
                series_left_out_no_scale_pair=int((status == "no_pairs").sum()))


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

rows_seed, rows_ser, left_out = [], [], []
UNI = pd.read_csv(REPO / "results" / "nb4_forecast" / "universe_series.csv.gz").query("fold == 'dev'")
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
                for (st, sub, met, role), (vals, cells, esum, n_set) in res.items():
                    if (sc == "V1V2") != (st == "E_del_col"):        # E_del_col only on V1V2; the rest elsewhere
                        continue
                    rows_seed.append(dict(model=mdl, variable=k, level=lvl, horizon=hz, version=V, seed=seed,
                                          scope=sc, set=st, subset=sub, metric=met, role=role,
                                          **summarise(vals, cells, esum, n_set, st, E["status"][rows])))
                    rows_ser += [dict(model=mdl, variable=k, level=lvl, horizon=hz, version=V, seed=seed, scope=sc,
                                      set=st, subset=sub, metric=met, series=names[i], value=vals[j],
                                      cells=int(cells[j]))
                                 for j, i in enumerate(sel) if np.isfinite(vals[j])]
    uni = set(UNI[(UNI.variable == k) & (UNI.level == lvl)].series)
    for i in np.flatnonzero(E["status"] != "ok"):                     # D48: evaluation scale 0 or without a pair
        if E["names"][i] not in uni:
            continue
        left_out.append(dict(fold="dev", variable=k, level=lvl, series=E["names"][i], ex=bool(E["ex"][i]),
                             reason=f"evaluation scale {E['status'][i]}", units="all units with this series"))
SS = pd.DataFrame(rows_seed)
DEV.mkdir(parents=True, exist_ok=True)
SS.to_csv(DEV / "scores_seed.csv", index=False)
keys = ["model", "variable", "level", "horizon", "version", "scope", "set", "subset", "metric", "role", "status"]
S = SS.groupby(keys).agg(seeds=("seed", "nunique"), series=("series", "first"), cells=("cells", "first"),
                         median=("median", "mean"), median_sd=("median", "std"), mean=("mean", "mean"),
                         mean_sd=("mean", "std"), loo_min=("loo_min", "mean"), loo_max=("loo_max", "mean"),
                         pooled=("pooled", "mean"),
                         series_left_out_scale_zero=("series_left_out_scale_zero", "first"),
                         series_left_out_no_scale_pair=("series_left_out_no_scale_pair", "first")).reset_index()
S.to_csv(DEV / "scores.csv", index=False)
PS = pd.DataFrame(rows_ser)
PS = PS.groupby(["model", "variable", "level", "horizon", "version", "scope", "set", "subset", "metric", "series"]).agg(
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
# Runtime outliers: runtime_s is wall time (perf_counter). A LightGBM search configuration or refit seed is flagged
# when it took more than RT_FLAG times the median of the same configuration (seed) in the other versions of the same
# (variable, level, horizon) and the excess is over RT_MIN_EXCESS_S (short aggregate fits differ by their rounds);
# the excess over that median is reported, not removed from runtime_s.
RT_FLAG, RT_MIN_EXCESS_S = 10, 600
_it = []
for u in units:
    s = u["settings"]
    if s["family"] != "lgbm" or not u.get("n_series"):
        continue
    for part in ("search", "refits"):
        for i, x in enumerate(u.get(part, [])):
            _it.append(dict(variable=s["variable"], level=s["level"], horizon=s["horizon"], version=s["version"],
                            part=part, item=i, runtime_s=x["runtime_s"]))
IT = pd.DataFrame(_it)
out_rows = []
for r in IT.itertuples():
    oth = IT[(IT.variable == r.variable) & (IT.level == r.level) & (IT.horizon == r.horizon) & (IT.part == r.part)
             & (IT.item == r.item) & (IT.version != r.version)].runtime_s
    if len(oth) and r.runtime_s > RT_FLAG * oth.median() and r.runtime_s - oth.median() > RT_MIN_EXCESS_S:
        out_rows.append(dict(family="lgbm", variable=r.variable, level=r.level, horizon=r.horizon, version=r.version,
                             part=r.part, item=r.item, runtime_s=round(r.runtime_s, 1),
                             median_other_versions_s=round(oth.median(), 1),
                             excess_s=round(r.runtime_s - oth.median(), 1)))
OUT = pd.DataFrame(out_rows, columns=["family", "variable", "level", "horizon", "version", "part", "item",
                                      "runtime_s", "median_other_versions_s", "excess_s"])
OUT.to_csv(DEV / "runtime_outliers.csv", index=False)
RT = RT.merge(OUT.groupby(["family", "variable", "level", "horizon", "version"]).excess_s.sum()
              .rename("flagged_excess_s").reset_index(), how="left",
              on=["family", "variable", "level", "horizon", "version"])
RT["flagged_excess_s"] = RT.flagged_excess_s.fillna(0.0)
RT.to_csv(DEV / "runtime.csv", index=False)
fam_h = (RT.groupby("family").runtime_s.sum() / 3600).round(3).to_dict()
fam_h_wo = ((RT.groupby("family").runtime_s.sum() - RT.groupby("family").flagged_excess_s.sum()) / 3600).round(3)\
    .to_dict()
# D48: a series a unit left out because its own-version training scale is 0 (or has no pair)
_vs_cache = {}
for u in units:
    st_ = u["settings"]
    if not u.get("dropped"):
        continue
    kk, VV = st_["variable"], st_["version"]
    if (VV, kk) not in _vs_cache:
        _vs_cache[(VV, kk)] = fc.version_series(VV, kk)
    x_, ok_ = _vs_cache[(VV, kk)]
    rr = np.array([ENTITIES.index(n) for n in u["dropped"]])
    m_, n_ = fc.weekly_scale_parts(x_[rr], ok_[rr], TRAIN)
    for n, why in zip(u["dropped"], fc.scale_status(m_, n_)):
        left_out.append(dict(fold="dev", variable=kk, level=st_["level"], series=n, ex=None,
                             reason=f"own-version training scale {why} ({VV})", units=u["key"]))
LO = pd.DataFrame(left_out)
LO = (LO.groupby(["fold", "variable", "level", "series", "reason"], dropna=False)
        .agg(ex=("ex", "first"), units=("units", lambda x: "; ".join(sorted(set(x))))).reset_index())
LO.to_csv(DEV / "series_left_out.csv", index=False)

# D48: E_del_col is reported as coverage first (dev fold = evaluation year 2017; universe buildings)
EDC = pd.read_csv(REPO / "results" / "nb4_forecast" / "edel_split_counts.csv").query("fold == 'dev'")
UC = pd.read_csv(REPO / "results" / "nb4_forecast" / "universe_counts.csv").query("fold == 'dev' and level == 'building'")
cov = []
for r in EDC.itertuples():
    uc = UC[UC.variable == r.variable].iloc[0]
    for V in ("V0", "V1", "V2", "V3"):
        n_ser = int(uc[f"ex_present_{V}"])
        status = ("no E_del_col cells" if r.del_col_cells_in_universe == 0 else
                  "no series, not forecastable" if V == "V0" else
                  "series present; accuracy on raw > 0 cells" + ("" if V != "V3" else " (V3 not in the dev loop)"))
        cov.append(dict(fold="dev", eval_year=int(r.eval_year), variable=r.variable, version=V, status=status,
                        buildings=int(r.del_col_buildings_in_universe), cells=int(r.del_col_cells_in_universe),
                        cells_zero=int(r.del_col_cells_in_universe_zero),
                        buildings_positive=int(r.del_col_buildings_in_universe_positive),
                        cells_positive=int(r.del_col_cells_in_universe_positive),
                        buildings_with_series_in_version=n_ser))
COV = pd.DataFrame(cov)
COV.to_csv(DEV / "coverage_E_del_col.csv", index=False)
dc = SS[(SS.set == "E_del_col") & (SS.scope == "V1V2")]
pos = EDC.set_index("variable").del_col_cells_in_universe_positive
summary = dict(tool="tools/nb4_dev_report.py", label="2017 = selection year, not out-of-sample", fold="dev",
               python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
               units=len(units), units_with_series=int(sum(1 for u in units if u.get("n_series"))),
               runtime_h_per_family=fam_h,
               runtime_h_per_family_without_flagged_excess=fam_h_wo,
               runtime_note=f"wall time (perf_counter); items over {RT_FLAG}x the same item's median in the other "
                            f"versions and over {RT_MIN_EXCESS_S} s above it are listed in runtime_outliers.csv "
                            "(excess not removed from runtime_s)",
               runtime_outliers=OUT.to_dict("records"),
               backend=sorted({u.get("backend") for u in units if u.get("backend")}),
               package_versions=[u.get("versions") for u in units if u.get("versions")][-1:],
               rows="D48: headline = MASE, median over series, all cells (PV: daytime nMAE, D35); secondary: C "
                    "and H truth > 0 (E_all, E_meas, E_rep), PV MASE on all cells (includes night zeros), E_del_col "
                    "raw > 0 (V1, V2)",
               checks=dict(no_test_year_used=all(u.get("test_years_used", []) == [] for u in units),
                           E_del_col_not_scored_for_V0=bool(not (SS[(SS.set == "E_del_col") & (SS.version == "V0")]
                                                                .series > 0).any()),
                           E_del_col_only_on_positive_raw_cells=bool((dc.subset == "truth>0").all()),
                           E_del_col_positive_cells_match_universe_counts=bool(all(
                               (dc[dc.variable == kk].cells == pos.get(kk, 0)).all() for kk in dc.variable.unique())),
                           left_out_matches_eval_scale_status=bool(sorted(map(tuple, LO[LO.reason.str.startswith(
                               "evaluation")][["variable", "level", "series"]].values.tolist())) == sorted(map(
                               tuple, pd.read_csv(REPO / "results" / "nb4_forecast" / "eval_scale_status.csv").query(
                                   "fold == 'dev'")[["variable", "level", "series"]].values.tolist()))),
                           zero_scale_series_not_scored=bool(not PS.merge(
                               LO[LO.reason.str.startswith("evaluation")][["variable", "level", "series"]],
                               on=["variable", "level", "series"]).shape[0])),
               series_left_out=LO.to_dict("records"),
               E_del_col_coverage=COV.to_dict("records"))
(DEV / "summary.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")

# tables.md: the report as markdown tables; every number is from the frames written above.
MODELS, VARS_ = ["naive_daily", "naive_weekly", "ridge", "lgbm"], ["E", "C", "H", "PV"]


def _f(x, d=3):
    return "–" if pd.isna(x) else f"{x:.{d}f}"


def _cell(r):
    if r is None:
        return "–"
    if r["status"] != "scored":
        return r["status"]
    return f"{_f(r['median'])} ({_f(r['mean'])}; {_f(r['loo_min'])}–{_f(r['loo_max'])})"


md = ["# NB4 development fold: 2017 = selection year, not out-of-sample", "",
      "Generated by `tools/nb4_dev_report.py`. Score cells: median over series (series mean; leave-one-series-out "
      "range of the mean). LightGBM: mean over seeds 0-2. Metric MASE, except PV's headline (daytime nMAE, D35). "
      "Rows follow D48. E_del_cell has no cell in the 2017 universe for any variable (edel_split_counts.csv), so it "
      "has no row.", ""]


def score_table(title, q):
    md.extend([f"## {title}", "",
               "| variable | level | scope | horizon | set | subset | metric | model | series | cells | V0 | V1 | V2 |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|---|"])
    g = S[q].copy()
    g["_v"], g["_m"] = g.variable.map(VARS_.index), g.model.map(MODELS.index)
    kk_ = ["variable", "level", "scope", "horizon", "set", "subset", "metric", "model"]
    g = g.sort_values(["_v", "level", "scope", "horizon", "set", "subset", "_m"])
    for kk, grp in g.groupby(kk_, sort=False):
        byv = {r["version"]: r for r in grp.to_dict("records")}
        r0 = next(iter(byv.values()))
        md.append("| " + " | ".join(list(kk) + [str(int(r0["series"])), str(int(r0["cells"]))]
                                    + [_cell(byv.get(V)) for V in ("V0", "V1", "V2")]) + " |")
    md.append("")


score_table("Headline rows", (S.role == "headline") & (S.status == "scored"))
score_table("Secondary rows (Heat and Cooling truth > 0; PV MASE on all cells, includes night zeros)",
            (S.role == "secondary") & (S.set != "E_del_col") & (S.status == "scored"))
md.extend(["## E_del_col: coverage first (D48)", "",
           "| variable | version | status | buildings | cells | cells with raw = 0 | buildings with raw > 0 | "
           "cells with raw > 0 | buildings with a series in the version |", "|---|---|---|---|---|---|---|---|---|"])
for r in COV.assign(_v=COV.variable.map(VARS_.index)).sort_values(["_v", "version"]).itertuples():
    md.append(f"| {r.variable} | {r.version} | {r.status} | {r.buildings} | {r.cells} | {r.cells_zero} | "
              f"{r.buildings_positive} | {r.cells_positive} | {r.buildings_with_series_in_version} |")
md.append("")
score_table("E_del_col: accuracy second, cells with raw > 0, V1- and V2-trained models (D48)",
            (S.set == "E_del_col") & (S.status != "no cells"))
md.extend(["## Selected configuration per unit", "",
           "Ridge: grid index (alpha); * = at the edge of the grid. LightGBM: configuration index (refits that hit "
           "the 3,000-round cap, of 3). Seasonal naive: no selection (daily and weekly are both reported).", "",
           "| family | variable | level | horizon | V0 | V1 | V2 | same across versions |",
           "|---|---|---|---|---|---|---|---|"])
SELm = SEL.assign(_v=SEL.variable.map(VARS_.index), _f=SEL.family.map(["ridge", "lgbm"].index))
for (fam, kv, lv, hz), grp in SELm.sort_values(["_f", "_v", "level", "horizon"]).groupby(
        ["family", "variable", "level", "horizon"], sort=False):
    cs = []
    for V in ("V0", "V1", "V2"):
        rr = grp[grp.version == V]
        if not len(rr):
            cs.append("–")
            continue
        rr = rr.iloc[0]
        cs.append(f"{int(rr.selected)} ({float(rr.selected_value):.3g}){'*' if bool(rr.at_grid_edge) else ''}"
                  if fam == "ridge" else f"{int(rr.selected)} (cap {int(rr.refits_at_round_cap)}/3)")
    md.append(f"| {fam} | {kv} | {lv} | {hz} | " + " | ".join(cs)
              + f" | {'yes' if bool(grp.same_across_versions.iloc[0]) else 'no'} |")
_rid, _lgb = SEL[SEL.family == "ridge"], SEL[SEL.family == "lgbm"]
_same = SEL.groupby(["family", "variable", "level", "horizon"]).same_across_versions.first().groupby("family")
md.extend(["", f"Ridge units at the grid edge: {int(_rid.at_grid_edge.astype(bool).sum())} of {len(_rid)}. "
               f"LightGBM refits at the round cap: {int(_lgb.refits_at_round_cap.sum())} of {3 * len(_lgb)}. "
               "Same selection in V0, V1 and V2: " + "; ".join(f"{fam_} {int(v.sum())} of {len(v)}"
                                                                for fam_, v in _same) + ".", ""])
md.extend(["## Runtime per family (wall time, 8 threads, local CPU)", "",
           "| family | units | recorded h | flagged excess h | without the excess h |", "|---|---|---|---|---|"])
for fam_, grp in RT.groupby("family"):
    md.append(f"| {fam_} | {len(grp)} | {grp.runtime_s.sum() / 3600:.2f} | {grp.flagged_excess_s.sum() / 3600:.2f} | "
              f"{(grp.runtime_s.sum() - grp.flagged_excess_s.sum()) / 3600:.2f} |")
md.append("")
for r in OUT.itertuples():
    md.append(f"Flagged: {r.family} {r.variable} {r.level} {r.horizon} {r.version}, {r.part} item {r.item}: "
              f"{r.runtime_s:.0f} s against a median of {r.median_other_versions_s:.1f} s in the other versions.")
md.extend(["", "## Series left out of MASE (D48)", "", "| variable | level | series | reason | units |",
           "|---|---|---|---|---|"])
for r in LO.itertuples():
    md.append(f"| {r.variable} | {r.level} | {r.series} | {r.reason} | {r.units} |")
(DEV / "tables.md").write_bytes(("\n".join(md) + "\n").encode("utf-8"))
print(json.dumps(summary, indent=1, default=str))
