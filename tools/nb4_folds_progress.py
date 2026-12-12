"""Progress of the D51 run (naives and LightGBM per fold) and an estimate of the time left. Reads only; changes nothing.

Units: (family, variable, level, horizon, version) x fold. V0-V2: naive, Ridge (D57) and LightGBM, folds dev, 2018-2022. V3
(LightGBM only, D51 step 2-3): the development search (tools/nb4_dev_run.py --versions V3), then folds dev, 2018-2022.
A unit is done when its run file exists (results/nb4_forecast/folds/runs/<unit>_<fold>.json; for the V3 search
results/nb4_forecast/dev/runs/lgbm_*_V3.json).

Time left (an estimate, not a measurement):
  LightGBM dev fold: the fold run's own time if done (fits + design build, progress JSON); else the development refit
    time (dev runs/*.json) x the median ratio fold-run / development-refit over the finished units (> 30 s).
  LightGBM test fold Y: the dev-fold time x (Y - 2014) / 3 (training rows grow with the training years); once test
    folds have finished, scaled by actual / predicted over the finished ones (> 60 s).
  Ridge: the fold run's dev-fold time if done, else the development run time; test fold Y x (Y - 2014) / 3 (the SVD
    cost grows with the training rows); calibrated on finished Ridge test folds like LightGBM.
  naive: its dev-fold run time per fold. V3 search: the V0 search time of the same unit; V3 folds: as V0.
Run from the repo root: python -E -P -X utf8 tools/nb4_folds_progress.py
"""
import json
import statistics
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEV = REPO / "results" / "nb4_forecast" / "dev" / "runs"
RUNS = REPO / "results" / "nb4_forecast" / "folds" / "runs"
PROG = REPO / "data" / "interim" / "nb4_folds" / "progress"
TESTS = ["2018", "2019", "2020", "2021", "2022"]
FOLDS = ["dev"] + TESTS


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def factor(fold: str) -> float:
    return 1.0 if fold == "dev" else (int(fold) - 2014) / 3


bases = sorted(p.stem for p in DEV.glob("*.json") if p.stem.split("_")[0] in ("naive", "ridge", "lgbm")
               and not p.stem.endswith("_V3"))
v3 = sorted(b.replace("_V0", "_V3") for b in bases if b.startswith("lgbm") and b.endswith("_V0"))

# LightGBM dev-fold time per unit
dev_ref, fold_dev = {}, {}
for b in bases + v3:
    d = load(DEV / f"{b}.json")
    if b.startswith("lgbm") and d:
        dev_ref[b] = sum(r["runtime_s"] for r in d["refits"])
    if b.startswith("ridge"):
        r = load(RUNS / f"{b}_dev.json")
        fold_dev[b] = r["runtime_s"] if r else d["runtime_s"]
        continue
    p = load(PROG / f"{b}_dev.progress.json")
    if p and len(p["refits"]) == 3:
        rf = list(p["refits"].values())
        fold_dev[b] = sum(r["fit_s"] for r in rf) + rf[0]["build_s"]
ratios = [fold_dev[b] / dev_ref[b] for b in fold_dev if b in dev_ref and dev_ref[b] > 30]
ratio = statistics.median(ratios) if ratios else 1.0


def t_dev(b: str) -> float:
    if b in fold_dev:
        return fold_dev[b]
    src = b if b in dev_ref else b.replace("_V3", "_V0")
    return dev_ref[src] * ratio


# calibration on finished test folds, per family
calib, cal_n = {}, {}
for fam in ("lgbm", "ridge"):
    pred_s, act_s, m = 0.0, 0.0, 0
    for b in bases + v3:
        if b.startswith(fam):
            for f in TESTS:
                r = load(RUNS / f"{b}_{f}.json")
                if r and r.get("runtime_s", 0) > 60:
                    pred_s, act_s, m = pred_s + t_dev(b) * factor(f), act_s + r["runtime_s"], m + 1
    calib[fam], cal_n[fam] = (act_s / pred_s if pred_s else 1.0), m

done, total, left = {}, {}, 0.0
for b in bases + v3:
    fam = b.split("_")[0] + (" V3" if b.endswith("_V3") else "")
    stages = ([("search", DEV / f"{b}.json")] if b.endswith("_V3") else []) + \
        [(f, RUNS / f"{b}_{f}.json") for f in FOLDS]
    for st, path in stages:
        total[fam] = total.get(fam, 0) + 1
        if path.exists():
            done[fam] = done.get(fam, 0) + 1
            continue
        if st == "search":
            left += load(DEV / f"{b.replace('_V3', '_V0')}.json")["runtime_s"]
        elif fam == "naive":
            r = load(RUNS / f"{b}_dev.json")
            left += r["runtime_s"] if r else 1.0
        else:
            left += t_dev(b) * factor(st) * (calib[b.split("_")[0]] if st != "dev" else 1.0)

nd, nt = sum(done.values()), sum(total.values())
print("units done / total: " + ", ".join(f"{k} {done.get(k, 0)}/{total[k]}" for k in total) + f"; all {nd}/{nt}")
print(f"estimated time left: {left / 3600:.0f} h ({left / 86400:.1f} days); dev ratio fold/refit median {ratio:.2f} "
      f"(range {min(ratios, default=1):.2f}-{max(ratios, default=1):.2f}, {len(ratios)} units); test-fold calibration "
      + ", ".join(f"{k} {calib[k]:.2f} ({cal_n[k]} units)" for k in calib))
