"""NB4 folds for the frozen designs (D51): seasonal naives (daily, weekly) and LightGBM, refitted per fold with the
development fold's settings, and every fitted model saved with its feature pipeline.

Folds (guide §8, D07): "dev" = train 2014-2016, predict 2017 (a REPRODUCTION of the development refits, the check
that gates the test folds); "2018" ... "2022" = train 2014 .. Y-1, predict Y. TEST FOLDS ARE RUN ONCE (D08): after
the run they are recorded as spent and no setting of these models may change.

Order: every unit's dev fold first, then 2018, ..., 2022 for every unit. The dev fold must reproduce the saved
development predictions (data/interim/nb4_dev/pred/) exactly, for every unit and seed; any difference stops the run
before a test year is touched.

Per unit (family, variable, level, horizon, version) and fold, with the development fold's rules (tools/nb4_dev_run.py):
  series: the fold's universe present in the version (universe_series.csv.gz) with an own-version scale on the fold's
          training years; inputs and targets of the version (forecast.version_series, version_weather); arrays cut at
          the last hour of the evaluation year, so no later value enters.
  seasonal naive: the version's value at t - 24 (... t - 168) / t - 168 (... t - 672), else the own-version mean of the
          fold's training years (counted).
  LightGBM: the development fold's selected configuration and, per seed 0-2, the development refit's best iteration as
          the number of rounds (D38 item 7: no early stopping, no evaluation-year target is used in training); features
          of D38 item 3 on the fold's own-version scale; 8 threads, deterministic.
Saved per unit and fold: predictions (data/interim/nb4_folds/pred/, kW, the evaluation year), LightGBM boosters
(data/interim/nb4_folds/models/*.txt.gz, LightGBM model text) and the feature pipeline in the run JSON
(results/nb4_forecast/folds/runs/: series names in code order, own-version scales, feature names, categorical column,
configuration, rounds, parameters, the naive fallback means, input hash, code hashes), so predictions with other inputs
can be made later without refitting (D53).
Run from the repo root: python -E -P -X utf8 -W ignore tools/nb4_fold_run.py [--families naive,lgbm]
  [--versions V0,V1,V2] [--folds dev,2018,2019,2020,2021,2022] [--vars E,C,H,PV] [--levels building,aggregate]
"""
import argparse
import gzip
import hashlib
import json
import platform
import sys
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from heew_io import ARCHIVE_SHA256, ENTITIES, YEAR   # noqa: E402
import forecast as fc                                # noqa: E402
import injection as inj                              # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--families", default="naive,lgbm")
ap.add_argument("--versions", default="V0,V1,V2")
ap.add_argument("--folds", default="dev,2018,2019,2020,2021,2022")
ap.add_argument("--vars", default="E,C,H,PV")
ap.add_argument("--levels", default="building,aggregate")
ap.add_argument("--horizons", default="h1,da")
args = ap.parse_args()

FAMILIES, VERSIONS, FOLDS = args.families.split(","), args.versions.split(","), args.folds.split(",")
VARS, LEVELS, HZ = args.vars.split(","), args.levels.split(","), args.horizons.split(",")
FOLD_YEAR = {"dev": 2017, "2018": 2018, "2019": 2019, "2020": 2020, "2021": 2021, "2022": 2022}
assert all(f in FOLD_YEAR for f in FOLDS) and FOLDS == sorted(FOLDS, key=lambda f: FOLD_YEAR[f])
SEEDS, THREADS = [0, 1, 2], 8
DESIGN = "D51"
DEV_RUNS = REPO / "results" / "nb4_forecast" / "dev" / "runs"
DEV_PRED = REPO / "data" / "interim" / "nb4_dev" / "pred"
WORK = REPO / "data" / "interim" / "nb4_folds"
PRED, MODELS, PROG = WORK / "pred", WORK / "models", WORK / "progress"
RUNS = REPO / "results" / "nb4_forecast" / "folds" / "runs"
for d in (PRED, MODELS, PROG, RUNS):
    d.mkdir(parents=True, exist_ok=True)
U_ALL = pd.read_csv(REPO / "results" / "nb4_forecast" / "universe_series.csv.gz", dtype={"fold": str})
HOL = inj.holiday_hours()


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


CODE = dict(tool=sha_file(Path(__file__)), forecast=sha_file(REPO / "src" / "forecast.py"))


class Fold:
    def __init__(self, fold: str):
        self.fold, self.year = fold, FOLD_YEAR[fold]
        self.TRAIN = (YEAR >= 2014) & (YEAR <= self.year - 1)
        self.EVAL = YEAR == self.year
        self.NCUT = int((YEAR <= self.year).sum())
        self.T0 = int(np.flatnonzero(self.EVAL)[0])
        self.NE = self.NCUT - self.T0
        assert np.flatnonzero(YEAR <= self.year)[-1] == self.NCUT - 1 and self.EVAL[self.T0:self.NCUT].all()
        self.CAL = fc.calendar(HOL)[:self.NCUT]
        self.U = U_ALL[U_ALL.fold == fold]
        self.S = {(p, hz): fc.samples(per, hz) for p, per in (("train", self.TRAIN), ("eval", self.EVAL)) for hz in HZ}
        for hz in HZ:
            tau, lead = self.S[("eval", hz)]
            assert np.array_equal(np.sort(tau + lead), np.arange(self.T0, self.NCUT)), "every evaluation hour once"
            assert (self.S[("train", hz)][0] + self.S[("train", hz)][1]).max() < self.T0


@lru_cache(maxsize=2)
def version_full(k: str, V: str):
    x, ok = fc.version_series(V, k)
    return x, ok, fc.version_weather(V)


def unit_data(F: Fold, k: str, level: str, V: str) -> dict:
    x, ok, w = version_full(k, V)
    x, ok, w = x[:, :F.NCUT], ok[:, :F.NCUT], w[:F.NCUT]
    u = F.U[(F.U.variable == k) & (F.U.level == level) & F.U[f"in_{V}"]]
    names = sorted(u.series)
    rows = np.array([ENTITIES.index(n) for n in names], dtype=int)
    own = fc.weekly_scale(x[rows], ok[rows], F.TRAIN[:F.NCUT])
    keep = np.isfinite(own) & (ok[rows] & F.TRAIN[None, :F.NCUT]).any(1)
    dropped = [n for n, kp in zip(names, keep) if not kp]
    names = [n for n, kp in zip(names, keep) if kp]
    rows, own = rows[keep], own[keep]
    return dict(names=names, rows=rows, own=own, x=x[rows], ok=ok[rows], w=w, dropped=dropped)


def input_hash(D) -> str:
    h = hashlib.sha256(json.dumps(list(D["names"])).encode())
    for a in (D["x"], D["ok"], D["w"], D["own"]):
        a = np.ascontiguousarray(a)
        h.update(f"{a.dtype.str}|{a.shape}|".encode())
        h.update(a.tobytes())
    return h.hexdigest()[:16]


def save_pred(name, names, P):
    np.savez_compressed(PRED / f"{name}.npz", pred=P.astype(np.float32), names=np.array(names))


def check_dev(name, names, P):
    """dev fold: the prediction must equal the saved development prediction (float32, NaN in the same places)."""
    z = np.load(DEV_PRED / f"{name}.npz")
    ref, new = z["pred"], P.astype(np.float32)
    assert [str(s) for s in z["names"]] == list(names), f"{name}: series differ from the development unit"
    same = ref.shape == new.shape and np.array_equal(np.isnan(ref), np.isnan(new)) and \
        np.array_equal(np.nan_to_num(ref), np.nan_to_num(new))
    if not same:
        d = np.nanmax(np.abs(ref.astype(float) - new)) if ref.shape == new.shape else np.inf
        raise SystemExit(f"STOP: {name}: dev fold does not reproduce the development prediction (max |diff| {d})")
    return True


def dev_unit(fam, k, level, hz, V):
    js = DEV_RUNS / f"{fam}_{k}_{level}_{hz}_{V}.json"
    if not js.exists():
        return None
    return json.loads(js.read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------------- families
def run_naive(F, k, level, hz, V, D):
    tau, lead = F.S[("eval", hz)]
    t = tau + lead
    fb_mean = np.array([np.nanmean(np.where(D["ok"][i] & F.TRAIN[:F.NCUT], D["x"][i], np.nan))
                        for i in range(len(D["rows"]))])
    out = {}
    for name, (period, kmax) in fc.NAIVE.items():
        f, fb = fc.seasonal_naive(D["x"], period, kmax, t, fb_mean)
        P = np.full((len(D["rows"]), F.NE), np.nan)
        P[:, t - F.T0] = f
        nm = f"{name}_{k}_{level}_{hz}_{V}"
        if F.fold == "dev":
            check_dev(nm, D["names"], P)
        save_pred(f"{nm}_{F.fold}", D["names"], P)
        out[name] = dict(fallback_cells=int(fb.sum()))
    return dict(models=out, pipeline=dict(fallback_mean=fb_mean.tolist()))


def run_lgbm(F, k, level, hz, V, D, dev, key):
    import lightgbm as lgb
    assert lgb.__version__ == "4.6.0", lgb.__version__
    ys = D["x"] / D["own"][:, None]
    NAMES = fc.feature_names(hz)
    CAT = [NAMES.index("series")]
    BASE = dict(feature_pre_filter=False, verbose=-1, max_bin=255, force_row_wise=True, deterministic=True,
                num_threads=THREADS)
    cfg = dev["configs"][dev["selected"]]
    rounds = {int(r["seed"]): int(r["best_iteration"]) for r in dev["refits"]}
    assert sorted(rounds) == SEEDS and all(1 <= r <= 3000 for r in rounds.values())
    prog_path = PROG / f"{key}.progress.json"
    prog = json.loads(prog_path.read_text()) if prog_path.exists() else {}
    if prog.get("input_hash") != D["input_hash"]:
        prog = dict(refits={}, input_hash=D["input_hash"])
    n = len(D["rows"])
    idx = np.arange(n)
    todo = [s for s in SEEDS if str(s) not in prog["refits"]]
    if todo:
        t1 = time.perf_counter()
        tau, lead = F.S[("train", hz)]
        X, t = fc.design(ys, idx, tau, lead, D["w"], F.CAL, hz, series_codes=idx)
        r = np.repeat(idx, len(tau))
        y = ys[idx[r], t].astype(np.float32)
        ok = D["ok"][idx[r], t]
        dtr = lgb.Dataset(X[ok], y[ok], feature_name=NAMES, categorical_feature=CAT, params=BASE, free_raw_data=True)
        dtr.construct()
        n_train_rows = int(ok.sum())
        del X, y, ok, r, t
        tau_e, lead_e = F.S[("eval", hz)]
        Xe, te = fc.design(ys, idx, tau_e, lead_e, D["w"], F.CAL, hz, series_codes=idx)
        re_ = np.repeat(idx, len(tau_e))
        build_s = time.perf_counter() - t1
        for s in todo:
            params = dict(BASE, **cfg, metric="l1", bagging_freq=1, bagging_seed=s, feature_fraction_seed=s)
            t2 = time.perf_counter()
            bst = lgb.train(params, dtr, num_boost_round=rounds[s])
            fit_s = time.perf_counter() - t2
            assert bst.current_iteration() == rounds[s]
            p = bst.predict(Xe, num_iteration=rounds[s])
            P = np.full((n, F.NE), np.nan)
            P[re_, te - F.T0] = p
            nm = f"lgbm_{k}_{level}_{hz}_{V}_s{s}"
            if F.fold == "dev":
                check_dev(nm, D["names"], P * D["own"][:, None])
            save_pred(f"{nm}_{F.fold}", D["names"], P * D["own"][:, None])
            mtxt = bst.model_to_string(num_iteration=rounds[s]).encode("utf-8")
            mp = MODELS / f"{nm}_{F.fold}.txt.gz"
            with gzip.GzipFile(mp, "wb", compresslevel=6, mtime=0) as fh:
                fh.write(mtxt)
            prog["refits"][str(s)] = dict(rounds=rounds[s], fit_s=fit_s, build_s=build_s, n_train_rows=n_train_rows,
                                          model_file=mp.name, model_sha=hashlib.sha256(mtxt).hexdigest()[:16],
                                          dev_reproduced=True if F.fold == "dev" else None)
            prog_path.write_text(json.dumps(prog, indent=1))
            print(f"  {key} seed {s}: {rounds[s]} rounds, {fit_s:.0f} s", flush=True)
        del dtr, Xe
    return dict(selected=dev["selected"], config=cfg, refits=[dict(seed=int(s), **v) for s, v in prog["refits"].items()],
                pipeline=dict(feature_names=NAMES, categorical=CAT, series_codes="index in names", params=dict(
                    BASE, **cfg, metric="l1", bagging_freq=1), seed_params=["bagging_seed", "feature_fraction_seed"],
                    own_scale_rule="mean |y_t - y_{t-168}| over the version's target pairs in the fold's training years",
                    design="forecast.design (D38 item 3)"))


# ------------------------------------------------------------------------------------------------------- loop
VERSIONS_INFO = dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__)
T_START = time.perf_counter()
for fold in FOLDS:
    F = Fold(fold)
    print(f"== fold {fold}: train {F.year - 1 - 2013} years (2014-{F.year - 1}), evaluate {F.year}", flush=True)
    for fam in FAMILIES:
        for k in VARS:
            for V in VERSIONS:
                for level in LEVELS:
                    for hz in HZ:
                        base = f"{fam}_{k}_{level}_{hz}_{V}"
                        key = f"{base}_{fold}"
                        dev = dev_unit(fam, k, level, hz, V)
                        if dev is None or not dev.get("n_series"):
                            print(f"{key}: no development unit with series; skipped", flush=True)
                            continue
                        settings = dict(design=DESIGN, family=fam, variable=k, level=level, horizon=hz, version=V,
                                        fold=fold, eval_year=F.year, train_years=[2014, F.year - 1],
                                        seeds=SEEDS if fam == "lgbm" else None, archive=ARCHIVE_SHA256[:16],
                                        dev_settings_hash=dev["settings_hash"], dev_input_hash=dev.get("input_hash"),
                                        selected=dev.get("selected"),
                                        rounds={int(r["seed"]): int(r["best_iteration"]) for r in dev["refits"]}
                                        if fam == "lgbm" else None)
                        h = hashlib.sha256(json.dumps(settings, sort_keys=True, default=str).encode()).hexdigest()[:16]
                        js = RUNS / f"{key}.json"
                        D = unit_data(F, k, level, V)
                        D["input_hash"] = ih = input_hash(D)
                        old = json.loads(js.read_text()) if js.exists() else {}
                        if old.get("settings_hash") == h and old.get("input_hash") == ih:
                            continue
                        if fold == "dev":
                            assert D["names"] == dev["names"], f"{key}: series differ from the development unit"
                        if not D["names"]:
                            js.write_text(json.dumps(dict(key=key, settings=settings, settings_hash=h, input_hash=ih,
                                                          n_series=0, dropped=D["dropped"]), indent=1))
                            continue
                        t0 = time.perf_counter()
                        print(f"{key}: {len(D['names'])} series", flush=True)
                        if fam == "naive":
                            res = run_naive(F, k, level, hz, V, D)
                        else:
                            import lightgbm as lgb
                            VERSIONS_INFO["lightgbm"] = lgb.__version__
                            res = run_lgbm(F, k, level, hz, V, D, dev, key)
                        rt = time.perf_counter() - t0
                        js.write_text(json.dumps(dict(
                            key=key, settings=settings, settings_hash=h, input_hash=ih, n_series=len(D["names"]),
                            names=D["names"], own_scale=D["own"].tolist(), dropped=D["dropped"], runtime_s=rt,
                            dev_reproduced=(fold == "dev"), code=CODE, backend=f"local CPU ({platform.processor()}), "
                            f"{THREADS} threads", versions=VERSIONS_INFO,
                            test_years_used=[] if fold == "dev" else [F.year], **res), indent=1, default=float))
                        print(f"{key}: done in {rt:.0f} s", flush=True)
    print(f"== fold {fold} finished at {time.perf_counter() - T_START:.0f} s", flush=True)
print(f"fold loop finished in {time.perf_counter() - T_START:.0f} s")
