"""Generate notebooks/NB3_injection.ipynb (NB3: injection benchmark, guide §11). Edit this file, never the notebook.

This version: the gap generator, the source stretches and the five cleaners, with ONE development seed (100) run end
to end as a smoke test (fill error, false-outlier rate). Development seeds are 100-104; test seeds 0-9 are never run
here (D08). Design choices: D27.

Run (from the repository root; about 15 min, mostly C-HEEW and C-BDG2 on 6 injected matrices):
  python -E -P -X utf8 tools/make_nb3_injection.py
  python -E -P -X utf8 -m jupyter nbconvert --to notebook --execute --inplace notebooks/NB3_injection.ipynb --ExecutePreprocessor.timeout=3600
Needs data/versions/flags/ from NB2.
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
# NB3 — Injection benchmark (smoke test on one development seed)

Guide §11 (injection protocol), §12 (FE, false-outlier rate), Eq. 13; D08 (test seeds run once), D14 (C-HEEW), D23–D24
(C-BDG2), D27 (NB3 design choices).

**Scope of this run:** the gap generator (empirical gap lengths, p_sim, sampling), the source stretches, the five
cleaners, and **development seed 100** end to end (fill error, false-outlier rate) for Electricity and Cooling (Tier A,
§11) at contamination rates 0.5 %, 2 % and 8 %. **Test seeds 0–9 are not run.** Stop after the smoke test for review.

**Inputs:** `data/raw/HEEW-20250912/` (archive SHA-256 `6e206eec…2726`); `data/versions/flags/` (M, Magg, EX; NB2).
**Outputs:** `results/nb3_injection/`: `gap_lengths.csv`, `gap_model.json`, `source_stretches.csv`,
`smoke_events.csv`, `smoke_injection.csv`, `smoke_fill_error.csv`, `smoke_fill_error_by_length.csv`,
`smoke_false_outliers.csv`, `summary.json`.
""")

code(r"""
import json, platform, sys, time
from pathlib import Path
import numpy as np, pandas as pd

REPO = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "CLAUDE.md").exists())
sys.path.insert(0, str(REPO / "src"))
from heew_io import load_energy, BN, BN_ROWS, GRID, NT, YEAR, ARCHIVE_SHA256, runs_of
import versions as vs, injection as inj, cleaners as cl

OUT = REPO / "results" / "nb3_injection"; OUT.mkdir(parents=True, exist_ok=True)
T0 = time.time(); CHECKS = {}
SMOKE_SEED = 100
assert SMOKE_SEED in inj.DEV_SEEDS and SMOKE_SEED not in inj.TEST_SEEDS      # D08: no test seed here
RAW = load_energy("raw")
VARS = ["E", "PV", "C", "H"]                 # gap model for all four
INJ_VARS = ["E", "C"]                        # injection: Tier A (guide §11, D05)
FL = {k: vs.load_version("flags", k) for k in VARS}
print("archive", ARCHIVE_SHA256[:12], "| seeds: smoke", SMOKE_SEED, "| dev", inj.DEV_SEEDS)
""")

md(r"""
## 1. Gap generator: empirical gap lengths and p_sim (D27)
A **building gap** is an interior run of raw-missing cells (empty or ≤ −0.01) between the building's first and last
valid raw reading. A **campus-wide episode** of a variable is a run of hours where ≥ 50 % of the active buildings are
raw-missing in that variable (the G rule of D15 applied to the variable). **p_sim** = campus-wide episodes /
(campus-wide episodes + building gaps that touch no campus-wide hour): the share of gap *events* that are simultaneous.
Building gaps that touch a campus-wide hour are part of that episode and are not counted again.
""")

code(r"""
MODEL, rows_len, rows_m = {}, [], []
BINS = [1, 2, 3, 4, 7, 13, 25, 49, 169, 10**6]
LAB = ["1", "2", "3", "4-6", "7-12", "13-24", "25-48", "49-168", ">168"]
for k in VARS:
    m = inj.gap_model(RAW[k][BN_ROWS]); MODEL[k] = m
    L = m["building_lengths"]
    for length, n in zip(*np.unique(L, return_counts=True)):
        rows_len.append(dict(variable=k, kind="building", length=int(length), events=int(n)))
    for length, n in zip(*np.unique(m["sim_lengths"], return_counts=True)):
        rows_len.append(dict(variable=k, kind="simultaneous", length=int(length), events=int(n)))
    q = np.percentile(L, [50, 75, 90, 95, 99]) if len(L) else [np.nan] * 5
    rows_m.append(dict(variable=k, building_gaps=m["n_building_gaps"], building_gaps_solo=m["n_building_gaps_solo"],
                       campus_episodes=m["n_campus_episodes"], p_sim=m["p_sim"],
                       sim_lengths=" ".join(map(str, m["sim_lengths"])),
                       sim_starts=" ".join(f"{GRID[s]:%Y-%m-%d %H:00}" for s in m["sim_starts"]),
                       cells_building_gaps=m["cells_building_gaps"], cells_campus_hours=m["cells_campus_hours"],
                       len_p50=q[0], len_p75=q[1], len_p90=q[2], len_p95=q[3], len_p99=q[4], len_max=int(L.max()) if len(L) else 0,
                       **{f"share_len_{b}": float(np.mean((L >= lo) & (L < hi))) for b, lo, hi in zip(LAB, BINS[:-1], BINS[1:])}))
GL = pd.DataFrame(rows_len); GL.to_csv(OUT / "gap_lengths.csv", index=False)
GM = pd.DataFrame(rows_m)
(OUT / "gap_model.json").write_text(GM.round(6).to_json(orient="records", indent=1), encoding="utf-8")
GM.round(4).T
""")

md(r"""
## 2. Source stretches (guide §11; D27)
Target groups: the four communities CN01–CN04 (disjoint; their union is the region). A **source stretch** of a group is
a maximal run of hours with Magg = 1 for that community (every non-EX member M = 1 or not installed; not a G, B or C
hour; D20). **Eligible cells**: members with M = 1 in those hours. The region (Total) is shown for reference: its
stretches are short (most runs < 24 h), so long gaps would rarely fit. Cells to inject = rate × eligible cells. Hours
are also split into the development period (2014–2017) and the test years (2018–2022).
""")

code(r"""
rows_s, ELIG = [], {}
for k in INJ_VARS:
    f = FL[k]
    for g in ["Total", *inj.GROUPS]:
        j = vs.AGGS.index(g); rows = vs.aggregate_rows(g, f["EX"]); mg = f["Magg"][j]
        el = inj.eligible_cells(f["M"], mg, rows)
        if g != "Total":
            ELIG[(k, g)] = (rows, el)
        st, ln = runs_of(mg)
        dev = YEAR <= 2017
        r = dict(variable=k, group=g, members=len(rows), stretches=len(ln), hours=int(mg.sum()),
                 hours_dev_2014_2017=int((mg & dev).sum()), hours_test_2018_2022=int((mg & ~dev).sum()),
                 stretch_len_p50=float(np.median(ln)) if len(ln) else 0, stretch_len_max=int(ln.max()) if len(ln) else 0,
                 hours_in_stretches_ge_24h=int(ln[ln >= 24].sum()), hours_in_stretches_ge_168h=int(ln[ln >= 168].sum()),
                 eligible_cells=int(el.sum()), eligible_cells_dev=int(el[:, dev].sum()))
        for rate in inj.RATES:
            r[f"inject_cells_{rate:.3f}"] = int(round(rate * el.sum()))
        rows_s.append(r)
SS = pd.DataFrame(rows_s); SS.to_csv(OUT / "source_stretches.csv", index=False)
CHECKS["communities_partition_region"] = bool(sum(len(vs.MEMBER_ROWS[g]) for g in inj.GROUPS) == len(vs.MEMBER_ROWS["Total"]))
SS
""")

md(r"""
## 3. Injection, development seed 100 (D27)
Per variable, community and rate, a NumPy generator seeded with (seed, variable, community, rate) draws events until
the injected cells reach rate × eligible cells. With probability p_sim an event is simultaneous (length from the
campus-wide episode lengths; every eligible member of the community over those hours); otherwise one member is drawn
uniformly, a length from the building gap lengths, and a start uniformly among the positions where that member is
eligible for the whole length. Events never overlap. A length that fits nowhere is redrawn; the redraws and the
realised length distribution show the truncation of long gaps. Masks at different rates are drawn independently.
""")

code(r"""
def rng_for(seed, k, g, rate):
    return np.random.default_rng(np.random.SeedSequence([seed, VARS.index(k), inj.GROUPS.index(g), inj.RATES.index(rate)]))

MASK, EV, rows_i = {}, [], []
for k in INJ_VARS:
    for rate in inj.RATES:
        full = np.zeros((len(BN), NT), bool)
        for g in inj.GROUPS:
            rows, el = ELIG[(k, g)]
            m, ev = inj.inject(rng_for(SMOKE_SEED, k, g, rate), el, rate, MODEL[k])
            full[rows] |= m
            CHECKS[f"{k}_{g}_{rate}_inside_eligible"] = bool((m <= el).all())
            for e in ev:
                EV.append(dict(seed=SMOKE_SEED, variable=k, group=g, rate=rate, kind=e["kind"],
                               building=BN[rows[e["member"]]] if e["member"] >= 0 else "all", start=GRID[e["start"]].strftime("%Y-%m-%d %H:00"),
                               start_idx=e["start"], length=e["length"], cells=e["cells"]))
            redraws = ev[-1]["redraws_total"] if ev else 0
            rows_i.append(dict(seed=SMOKE_SEED, variable=k, group=g, rate=rate, eligible=int(el.sum()), target=int(round(rate * el.sum())),
                               injected=int(m.sum()), realised_rate=m.sum() / el.sum(), events=len(ev),
                               simultaneous=sum(e["kind"] == "simultaneous" for e in ev), redraws=redraws))
        MASK[(k, rate)] = full
EVD = pd.DataFrame(EV); EVD.to_csv(OUT / "smoke_events.csv", index=False)
INJ = pd.DataFrame(rows_i); INJ.to_csv(OUT / "smoke_injection.csv", index=False)
CHECKS["realised_rate_within_one_event"] = bool((INJ.injected >= INJ.target).all() and
    (INJ.injected - INJ.target <= max(MODEL[k]["building_lengths"].max() for k in INJ_VARS) * 100).all())
real = EVD[EVD.kind == "building"].groupby(["variable", "rate"]).length.describe(percentiles=[.5, .9, .99])
print(INJ.groupby(["variable", "rate"])[["eligible", "target", "injected", "events", "simultaneous", "redraws"]].sum())
real
""")

md(r"""
## 4. Cleaners on the injected data, seed 100 (guide §11 table; Eq. 13)
Each cleaner runs on the whole raw building matrix of the variable with the injected cells emptied. **Fill error**
FE = mean over injected cells that the cleaner filled of |filled − raw| / scale, with scale = mean |r_t − r_{t−168}|
over the building's M = 1 pairs in the development training years 2014–2016 (Eq. 7; all years if none); coverage =
share of injected cells filled. **False-outlier rate** = share of the true measured values (M = 1, not injected) that
the cleaner deletes or replaces.
""")

code(r"""
M_LBL = ["1", "2-3", "4-24", "25-168", ">168"]
def len_bin(L):
    return np.select([L == 1, L <= 3, L <= 24, L <= 168], M_LBL[:4], M_LBL[4])

def scales(raw_b, M):
    v = np.where(M, raw_b, np.nan)
    d = np.abs(v[:, 168:] - v[:, :-168])
    early = (YEAR[168:] <= 2016)[None, :]
    s = np.nanmean(np.where(early, d, np.nan), axis=1)
    s_all = np.nanmean(d, axis=1)
    return np.where(np.isfinite(s) & (s > 0), s, np.where(np.isfinite(s_all) & (s_all > 0), s_all, np.nan))

rows_fe, rows_fl, rows_fo = [], [], []
for k in INJ_VARS:
    raw_b = RAW[k][BN_ROWS]; M = FL[k]["M"]
    with np.errstate(all="ignore"):
        sc = scales(raw_b, M)
    for rate in inj.RATES:
        mask = MASK[(k, rate)]
        lenmap = np.zeros(mask.shape, int)
        e = EVD[(EVD.variable == k) & (EVD.rate == rate)]
        for _, r in e.iterrows():
            rr = vs.MEMBER_ROWS[r.group] if r.building == "all" else [BN.index(r.building)]
            for i in rr:
                lenmap[i, r.start_idx:r.start_idx + r.length] = np.where(mask[i, r.start_idx:r.start_idx + r.length], r.length, lenmap[i, r.start_idx:r.start_idx + r.length])
        raw_inj = raw_b.copy(); raw_inj[mask] = np.nan
        truth = raw_b[mask]; ok_sc = np.isfinite(sc)[np.nonzero(mask)[0]]
        Ls = lenmap[mask]
        for name in cl.CLEANERS:
            t1 = time.time()
            y, changed = cl.run(name, raw_inj, k)
            fill = y[mask]
            filled = ~np.isnan(fill) & ok_sc
            err = np.abs(fill - truth) / sc[np.nonzero(mask)[0]]
            rows_fe.append(dict(seed=SMOKE_SEED, variable=k, rate=rate, cleaner=name, injected=int(mask.sum()),
                                coverage=float((~np.isnan(fill)).mean()), cells_scored=int(filled.sum()),
                                FE=float(err[filled].mean()) if filled.any() else np.nan,
                                MAE_raw_units=float(np.abs(fill - truth)[filled].mean()) if filled.any() else np.nan))
            for b in M_LBL:
                sel = filled & (len_bin(Ls) == b)
                rows_fl.append(dict(seed=SMOKE_SEED, variable=k, rate=rate, cleaner=name, gap_length=b,
                                    injected=int((len_bin(Ls) == b).sum()), cells_scored=int(sel.sum()),
                                    FE=float(err[sel].mean()) if sel.any() else np.nan))
            true_meas = M & ~mask
            fo = changed & true_meas
            rows_fo.append(dict(seed=SMOKE_SEED, variable=k, rate=rate, cleaner=name, true_measured_cells=int(true_meas.sum()),
                                deleted_or_replaced=int(fo.sum()), false_outlier_rate=fo.sum() / true_meas.sum(),
                                buildings_affected=int(fo.any(1).sum()), runtime_s=round(time.time() - t1, 1)))
            print(k, rate, name, round(time.time() - t1), "s", flush=True)
FE = pd.DataFrame(rows_fe); FE.to_csv(OUT / "smoke_fill_error.csv", index=False)
FL_ = pd.DataFrame(rows_fl); FL_.to_csv(OUT / "smoke_fill_error_by_length.csv", index=False)
FO = pd.DataFrame(rows_fo); FO.to_csv(OUT / "smoke_false_outliers.csv", index=False)
CHECKS["C0_fills_nothing"] = bool((FE[FE.cleaner == "C0"].coverage == 0).all())
CHECKS["C-BDG2_fills_nothing"] = bool((FE[FE.cleaner == "C-BDG2"].coverage == 0).all())
CHECKS["C-HEEW_fills_every_injected_cell"] = bool((FE[FE.cleaner == "C-HEEW"].coverage == 1).all())
CHECKS["fill_only_cleaners_change_no_value"] = bool((FO[FO.cleaner.isin(["C0", "C-lin", "C-snaive"])].deleted_or_replaced == 0).all())
print(FE.pivot_table(index=["variable", "rate"], columns="cleaner", values="FE").round(3).to_string())
print(FE.pivot_table(index=["variable", "rate"], columns="cleaner", values="coverage").round(3).to_string())
print(FO.pivot_table(index=["variable", "rate"], columns="cleaner", values="false_outlier_rate").round(5).to_string())
""")

md(r"""
## 5. Summary and checks
""")

code(r"""
S = dict(notebook="NB3_injection (smoke test)", python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
         archive_sha256=ARCHIVE_SHA256, runtime_s=round(time.time() - T0, 1), seeds_run=[SMOKE_SEED], test_seeds_run=[],
         checks=CHECKS, gap_model=GM.round(6).to_dict("records"), source_stretches=SS.to_dict("records"),
         injection=INJ.to_dict("records"), fill_error=FE.round(6).to_dict("records"),
         false_outliers=FO.round(8).to_dict("records"))
(OUT / "summary.json").write_text(json.dumps(S, indent=1, default=float), encoding="utf-8")
assert all(CHECKS.values()), {k: v for k, v in CHECKS.items() if not v}
print("NB3 smoke test done;", len(CHECKS), "checks true; runtime", round(time.time() - T0), "s")
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3",
                                                                "language": "python"}})
path = REPO / "notebooks" / "NB3_injection.ipynb"
nbf.write(nb, path)
print("wrote", path.relative_to(REPO), len(cells), "cells")
