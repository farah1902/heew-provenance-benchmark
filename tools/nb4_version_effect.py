"""D53: version effect = training effect + input effect, from predictions with swapped inputs (no refit).

For a model trained on version A and fed the inputs of version B, S(A, B) = its score (median over series). For V1 (and
V2) against V0 (pre-stated, D53): total = S(V1, V1) - S(V0, V0); training = S(V1, V0) - S(V0, V0) (same inputs);
input = S(V0, V1) - S(V0, V0) (same model); interaction = total - training - input.

Models (the saved fits; nothing is refitted):
  seasonal naives  the fold runner's run JSON (results/nb4_forecast/folds/runs/naive_*_<fold>.json): series names and
                   the fallback means of A's training years; B's values at t - 24 ... / t - 168 ...
  Ridge            data/interim/nb4_dev/models/ridge_*.npz (D52): per series the standardisation, coefficients, selected
                   alpha, temperature z-score and own-version scale of A
  LightGBM         the fold runner's boosters (data/interim/nb4_folds/models/lgbm_*_s<seed>_<fold>.txt.gz) and run JSON
                   (names in code order, own-version scales, rounds per seed)
Inputs of B (D53 a, b): B's load values (every lag and rolling mean, the Ridge seasonal-naive input fill and mask) and
B's weather, through A's pipeline: A's own-version scale, A's series codes, A's temperature z-score, A's fallback mean.
Series: those of A present in B's unit; the decomposition uses scope V0V1V2 (series in the V0, V1 and V2 units of the
model), so the four scores of an effect share their series. Check (D53 d): S(A, A) from this code reproduces the saved
prediction of every unit and seed exactly (float32), else the unit stops with an error.
Scoring: tools/nb4_dev_report.py's (src/nb4_scoring.py), headline rows of E^all, E^meas and E^rep (D48: MASE, all
cells; PV daytime nMAE), guide scale; LightGBM per seed 0-2, then the mean of the medians.
Development fold only for now ("selection year": 2017 selected the configurations); test folds later from the saved
models (D51 item 10). Units whose saved model is not there yet are listed as pending.
Outputs: results/nb4_forecast/version_effect/<fold>/scores.csv (every S(A, B) and seed), decomposition.csv,
checks.json; swapped predictions in data/interim/nb4_version_effect/pred/ (git-ignored).
Run from the repo root: python -E -P -X utf8 -W ignore tools/nb4_version_effect.py [--families naive,ridge,lgbm]
  [--threads 4]
"""
import argparse
import gzip
import json
import sys
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from heew_io import ENTITIES, YEAR   # noqa: E402
import deep                          # noqa: E402
import forecast as fc                # noqa: E402
import injection as inj              # noqa: E402
import nb4_models as nbm             # noqa: E402
from nb4_scoring import eval_sets, per_series, row_specs  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--fold", default="dev", choices=["dev"])
ap.add_argument("--families", default="naive,ridge,lgbm")
ap.add_argument("--vars", default="E,C,H,PV")
ap.add_argument("--levels", default="building,aggregate")
ap.add_argument("--horizons", default="h1,da")
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--out", default=None, help="another output folder (code checks); default results/.../<fold>")
args = ap.parse_args()

FOLD, YEAR_EVAL = args.fold, 2017
VERSIONS, SEEDS = ["V0", "V1", "V2"], [0, 1, 2]
PAIRS = [("V0", "V0"), ("V1", "V1"), ("V2", "V2"), ("V1", "V0"), ("V2", "V0"), ("V0", "V1"), ("V0", "V2")]
SETS3 = ["E_all", "E_meas", "E_rep"]
TRAIN = (YEAR >= 2014) & (YEAR <= YEAR_EVAL - 1)
EVAL = YEAR == YEAR_EVAL
NCUT = int((YEAR <= YEAR_EVAL).sum())
T0 = int(np.flatnonzero(EVAL)[0])
NE = NCUT - T0
CAL = fc.calendar(inj.holiday_hours())[:NCUT]
SAMP = {hz: fc.samples(EVAL, hz) for hz in ("h1", "da")}
FRUNS = REPO / "results" / "nb4_forecast" / "folds" / "runs"
DEV_PRED = REPO / "data" / "interim" / "nb4_dev" / "pred"
RIDGE_MODELS = REPO / "data" / "interim" / "nb4_dev" / "models"
BOOSTERS = REPO / "data" / "interim" / "nb4_folds" / "models"
OUT = Path(args.out) if args.out else REPO / "results" / "nb4_forecast" / "version_effect" / FOLD
SWAP = (OUT / "pred") if args.out else REPO / "data" / "interim" / "nb4_version_effect" / "pred"
for d in (OUT, SWAP):
    d.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=3)
def version_full(k, V):
    x, ok = fc.version_series(V, k)
    return x[:, :NCUT], fc.version_weather(V)[:NCUT]


def inputs_of(k, B, names_A, names_B):
    """B's load values aligned to A's series (NaN rows where B has no such series) and B's weather."""
    x, w = version_full(k, B)
    inB = np.array([n in set(names_B) for n in names_A])
    xa = np.full((len(names_A), NCUT), np.nan)
    rows = np.array([ENTITIES.index(n) for n in names_A], dtype=int)
    xa[inB] = x[rows[inB]]
    return xa, w, inB


def same32(ref, new):
    ref, new = np.asarray(ref, np.float32), np.asarray(new, np.float32)
    return ref.shape == new.shape and np.array_equal(np.isnan(ref), np.isnan(new)) and \
        np.array_equal(np.nan_to_num(ref), np.nan_to_num(new))


def fold_json(fam, k, level, hz, V):
    p = FRUNS / f"{fam}_{k}_{level}_{hz}_{V}_{FOLD}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


# ------------------------------------------------------------------------------------------------- predictors
def predict_naive(k, level, hz, A, B, names_B):
    j = fold_json("naive", k, level, hz, A)
    names = j["names"]
    xa, _, inB = inputs_of(k, B, names, names_B)
    tau, lead = SAMP[hz]
    t = tau + lead
    out = {}
    for model, (period, kmax) in fc.NAIVE.items():
        f, fb = fc.seasonal_naive(xa, period, kmax, t, np.array(j["pipeline"]["fallback_mean"]))
        P = np.full((len(names), NE), np.nan)
        P[:, t - T0] = f
        P[~inB] = np.nan
        out[(model, None)] = (names, P.astype(np.float32), int(fb[inB].sum()))
    return out


def predict_ridge(k, level, hz, A, B, names_B):
    z = np.load(RIDGE_MODELS / f"ridge_{k}_{level}_{hz}_{A}.npz")
    names, own, best = [str(n) for n in z["names"]], z["own"], int(z["selected"])
    assert np.allclose(z["alphas"], nbm.RIDGE_ALPHAS_D52)
    xa, w, inB = inputs_of(k, B, names, names_B)
    ys = xa / own[:, None]
    yf, _ = deep.snaive_fill(ys)
    mf = np.where(np.isfinite(ys), 0.0, 1.0)
    temp = pd.Series(w[:, 0]).interpolate(limit_direction="both").to_numpy()
    temp_z = (temp - float(z["temp_mu"])) / float(z["temp_sd"])                # A's z-score (D53 b)
    tau, lead = SAMP[hz]
    n = len(names)
    XL, tv = fc.design(yf, np.arange(n), tau, lead, w, CAL, hz)
    XM, _ = fc.design(mf, np.arange(n), tau, lead, w, CAL, hz)
    nl = len(fc.LAGS_ISSUE) + len(fc.LAGS_TARGET) + len(fc.ROLL)
    XL, XM = XL[:, :nl].reshape(n, len(tau), nl), XM[:, :nl].reshape(n, len(tau), nl)
    XM = np.where(np.isfinite(XM), XM, 1.0)
    XL = np.where(np.isfinite(XL), XL, 0.0)
    base = fc.tao_terms(tau + lead, temp_z)
    if hz == "da":
        base = np.column_stack([base, fc.lead_onehot(lead)])
    tcol = (tau + lead) - T0
    P = np.full((n, NE), np.nan, np.float32)
    for i in np.flatnonzero(inB):
        Xv = np.column_stack([base, XL[i], XM[i]])
        m = dict(mu=z["mu"][i], sd=z["sd"][i], coef=z["coef"][i], ym=float(z["ym"][i]))
        P[i, tcol] = nbm.ridge_predict(m, Xv)[:, best].astype(np.float32)   # as the run: (8760, 20), then alpha
    return {("ridge", None): (names, (P * own[:, None]).astype(np.float32), None)}


def predict_lgbm(k, level, hz, A, B, names_B):
    import lightgbm as lgb
    assert lgb.__version__ == "4.6.0", lgb.__version__
    j = fold_json("lgbm", k, level, hz, A)
    names, own = j["names"], np.array(j["own_scale"])
    rounds = {int(r["seed"]): int(r["rounds"]) for r in j["refits"]}
    xa, w, inB = inputs_of(k, B, names, names_B)
    ys = xa / own[:, None]
    n = len(names)
    idx = np.arange(n)
    tau, lead = SAMP[hz]
    Xe, te = fc.design(ys, idx, tau, lead, w, CAL, hz, series_codes=idx)
    re_ = np.repeat(idx, len(tau))
    out = {}
    for s in SEEDS:
        with gzip.open(BOOSTERS / f"lgbm_{k}_{level}_{hz}_{A}_s{s}_{FOLD}.txt.gz", "rb") as fh:
            bst = lgb.Booster(model_str=fh.read().decode("utf-8"))
        p = bst.predict(Xe, num_iteration=rounds[s], num_threads=args.threads)
        P = np.full((n, NE), np.nan)
        P[re_, te - T0] = p
        P = P * own[:, None]
        P[~inB] = np.nan
        out[("lgbm", s)] = (names, P.astype(np.float32), None)
    return out


def saved_pred(model, k, level, hz, V, seed):
    f = f"{model}_{k}_{level}_{hz}_{V}" + (f"_s{seed}" if seed is not None else "")
    z = np.load(DEV_PRED / f"{f}.npz")
    return [str(n) for n in z["names"]], z["pred"]


def available(fam, k, level, hz):
    if fam == "naive":
        return all(fold_json("naive", k, level, hz, V) for V in VERSIONS)
    if fam == "ridge":
        return all((RIDGE_MODELS / f"ridge_{k}_{level}_{hz}_{V}.npz").exists() for V in VERSIONS)
    return all(fold_json("lgbm", k, level, hz, V) and all(
        (BOOSTERS / f"lgbm_{k}_{level}_{hz}_{V}_s{s}_{FOLD}.txt.gz").exists() for s in SEEDS) for V in VERSIONS)


def unit_names(fam, k, level, hz, V):
    if fam == "ridge":
        return [str(n) for n in np.load(RIDGE_MODELS / f"ridge_{k}_{level}_{hz}_{V}.npz")["names"]]
    return fold_json(fam, k, level, hz, V)["names"]


PREDICT = dict(naive=predict_naive, ridge=predict_ridge, lgbm=predict_lgbm)

# ------------------------------------------------------------------------------------------------------- loop
rows, checks, pending, fallback = [], [], [], []
T_START = time.perf_counter()
for k in args.vars.split(","):
    for level in args.levels.split(","):
        E = None
        for fam in args.families.split(","):
            for hz in args.horizons.split(","):
                if not available(fam, k, level, hz):
                    pending.append(f"{fam}_{k}_{level}_{hz}")
                    continue
                E = E or eval_sets(k, level, YEAR_EVAL)
                names_V = {V: unit_names(fam, k, level, hz, V) for V in VERSIONS}
                if not all(names_V.values()):
                    continue
                scope = set.intersection(*[set(v) for v in names_V.values()])
                heads = {st: next((s2, m2) for s2t, s2, m2, ro in row_specs(k) if s2t == st and ro == "headline")
                         for st in SETS3}
                t0 = time.perf_counter()
                for A, B in PAIRS:
                    res = PREDICT[fam](k, level, hz, A, B, names_V[B])
                    for (model, seed), (names, P, fb) in res.items():
                        if A == B:                                      # D53 d: reproduces the saved prediction
                            n_ref, ref = saved_pred(model, k, level, hz, A, seed)
                            ok = n_ref == names and same32(ref, P)
                            checks.append(dict(model=model, variable=k, level=level, horizon=hz, version=A,
                                               seed=seed, reproduced=bool(ok)))
                            if not ok:
                                raise SystemExit(f"STOP: {model} {k} {level} {hz} {A} s{seed}: S(A, A) does not "
                                                 "reproduce the saved prediction")
                        else:
                            f = f"{model}_{k}_{level}_{hz}_{A}_in{B}" + (f"_s{seed}" if seed is not None else "")
                            np.savez_compressed(SWAP / f"{f}_{FOLD}.npz", pred=P, names=np.array(names))
                        if fb is not None:
                            fallback.append(dict(model=model, variable=k, level=level, horizon=hz, train=A, inputs=B,
                                                 fallback_cells=fb))
                        sel = [i for i, nm in enumerate(names) if nm in scope]
                        r_ = np.array([E["row"][names[i]] for i in sel])
                        out = per_series(P.astype(float)[sel], E, r_, k)
                        for st in SETS3:
                            sub, met = heads[st]
                            v = out[(st, sub, met, "headline")][0]
                            okv = np.isfinite(v)
                            rows.append(dict(model=model, variable=k, level=level, horizon=hz, train=A, inputs=B,
                                             seed=seed, set=st, subset=sub, metric=met, scope="V0V1V2",
                                             series=int(okv.sum()),
                                             median=float(np.median(v[okv])) if okv.any() else np.nan))
                print(f"{fam} {k} {level} {hz}: {len(scope)} series in scope, {time.perf_counter() - t0:.0f} s",
                      flush=True)

SC = pd.DataFrame(rows)
SC.to_csv(OUT / "scores.csv", index=False)
keys = ["model", "variable", "level", "horizon", "set", "subset", "metric", "scope"]
S = SC.groupby(keys + ["train", "inputs"]).agg(median=("median", "mean"), median_sd=("median", "std"),
                                                seeds=("seed", "nunique"), series=("series", "first")).reset_index()
dec = []
for kk, g in S.groupby(keys):
    m = {(r.train, r.inputs): r.median for r in g.itertuples()}
    nser = int(g.series.max())
    for B in ("V1", "V2"):
        if not all(p in m for p in [("V0", "V0"), (B, B), (B, "V0"), ("V0", B)]):
            continue
        tot, tr, inp = m[(B, B)] - m[("V0", "V0")], m[(B, "V0")] - m[("V0", "V0")], m[("V0", B)] - m[("V0", "V0")]
        dec.append(dict(zip(keys, kk), versus=B, label="selection year", series=nser, S_V0_V0=m[("V0", "V0")],
                        S_B_B=m[(B, B)], S_B_V0=m[(B, "V0")], S_V0_B=m[("V0", B)], total=tot, training=tr,
                        input=inp, interaction=tot - tr - inp))
DEC = pd.DataFrame(dec)
DEC.to_csv(OUT / "decomposition.csv", index=False)
CK = pd.DataFrame(checks)
FB = pd.DataFrame(fallback)
naive_train = DEC[DEC.model.str.startswith("naive")] if len(DEC) else DEC
summary = dict(decision="D53", fold=FOLD, label="selection year (2017 selected the configurations)",
               reproduced=f"{int(CK.reproduced.sum())} of {len(CK)}" if len(CK) else "0 of 0",
               pending=pending, rows=len(DEC),
               naive_training_effect_max_abs=float(naive_train.training.abs().max()) if len(naive_train) else None,
               naive_training_effect_nonzero_rows=int((naive_train.training != 0).sum()) if len(naive_train) else None,
               naive_fallback_cells_by_inputs=FB.groupby(["train", "inputs"]).fallback_cells.sum().to_dict()
               if len(FB) else {}, deep_models="deferred (D53 f): no saved weights; refits 3.70 GPU-h > 1 h",
               runtime_s=time.perf_counter() - T_START)
summary["naive_fallback_cells_by_inputs"] = {f"{a}|{b}": int(v) for (a, b), v in
                                             summary["naive_fallback_cells_by_inputs"].items()}
(OUT / "checks.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
pd.set_option("display.width", 220)
if len(DEC):
    print(DEC[DEC.level == "building"].round(4).to_string(index=False))
print(json.dumps(summary))
