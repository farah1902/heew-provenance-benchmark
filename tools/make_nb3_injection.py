"""Generate notebooks/NB3_injection.ipynb (NB3: injection benchmark, guide §11). Edit this file, never the notebook.

This version: the gap generator, the source stretches and the five cleaners, with ONE development seed (100) run end
to end as a smoke test (fill error, false-outlier rate, hard-case tags) on all four variables. Development seeds are
100-104 and inject in 2014-2017 only; test seeds 0-9 are never run here (D08). Design: D27 as accepted with D29.

Run (from the repository root; about 40 min, mostly C-HEEW and C-BDG2 on 12 injected matrices):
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

Guide §11 (injection protocol), §12 (FE, false-outlier rate), Eq. 13; D08 (test seeds run once), D14 (C-HEEW), D23 and
D28 (C-BDG2, no guard), D27 as accepted with D29 (nested masks, development years, hard-case tags, common-cell FE).

**Scope of this run:** the gap generator (empirical gap lengths, p_sim, sampling), the source stretches, the five
cleaners, and **development seed 100** end to end for all four variables (Electricity, PV, Cooling, Heat), the four
communities and the rates 0.5 %, 2 % and 8 %. Development seeds inject in **2014–2017 only** (D29b). **Seeds 101–104
and test seeds 0–9 are not run.** Stop after the smoke test for review.

**Inputs:** `data/raw/HEEW-20250912/` (archive SHA-256 `6e206eec…2726`); `data/versions/flags/` (M, Magg, EX; NB2).
**Outputs:** `results/nb3_injection/`: `gap_lengths.csv`, `gap_model.json`, `source_stretches.csv`,
`smoke_events.csv.gz`, `smoke_injection.csv`, `smoke_gap_lengths.csv`, `smoke_hard_case_counts.csv`,
`smoke_coverage.csv`, `smoke_fill_error.csv`, `smoke_fill_error_by_tag.csv`, `smoke_false_outliers.csv`,
`summary.json`.
""")

code(r"""
import hashlib, json, platform, sys, time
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
Y0, Y1 = inj.DEV_YEARS                                                       # D29b: 2014-2017
INJ_HOURS = (YEAR >= Y0) & (YEAR <= Y1)
RAW = load_energy("raw")
VARS = ["E", "PV", "C", "H"]
FL = {k: vs.load_version("flags", k) for k in VARS}
print("archive", ARCHIVE_SHA256[:12], "| smoke seed", SMOKE_SEED, "| dev seeds", inj.DEV_SEEDS,
      "| injection years", Y0, "-", Y1, "| test seeds NOT run")
""")

md(r"""
## 1. Gap generator: empirical gap lengths and p_sim (D27)
A **building gap** is an interior run of raw-missing cells (empty or ≤ −0.01) between the building's first and last
valid raw reading. A **campus-wide episode** of a variable is a run of hours where ≥ 50 % of the active buildings are
raw-missing in that variable (the G rule of D15 applied to the variable). **p_sim** = campus-wide episodes /
(campus-wide episodes + building gaps that touch no campus-wide hour): the share of gap *events* that are simultaneous.
Building gaps that touch a campus-wide hour are part of that episode and are not counted again. **Sampling:** a
building event draws its length uniformly from the list of solo building-gap lengths (so with their empirical
frequencies); a simultaneous event draws from the list of campus-wide episode lengths.
""")

code(r"""
MODEL, rows_len, rows_m = {}, [], []
for k in VARS:
    m = inj.gap_model(RAW[k][BN_ROWS]); MODEL[k] = m
    L = m["building_lengths"]
    for length, n in zip(*np.unique(L, return_counts=True)):
        rows_len.append(dict(variable=k, kind="building", length=int(length), events=int(n)))
    for length, n in zip(*np.unique(m["sim_lengths"], return_counts=True)):
        rows_len.append(dict(variable=k, kind="simultaneous", length=int(length), events=int(n)))
    q = np.percentile(L, [50, 75, 90, 95, 99]) if len(L) else [np.nan] * 5
    lb = inj.length_bin(L)
    rows_m.append(dict(variable=k, building_gaps=m["n_building_gaps"], building_gaps_solo=m["n_building_gaps_solo"],
                       campus_episodes=m["n_campus_episodes"], p_sim=m["p_sim"],
                       sim_lengths=" ".join(map(str, m["sim_lengths"])),
                       sim_starts=" ".join(f"{GRID[s]:%Y-%m-%d %H:00}" for s in m["sim_starts"]),
                       cells_building_gaps=m["cells_building_gaps"], cells_campus_hours=m["cells_campus_hours"],
                       len_mean=float(L.mean()) if len(L) else np.nan, len_p50=q[0], len_p75=q[1], len_p90=q[2],
                       len_p95=q[3], len_p99=q[4], len_max=int(L.max()) if len(L) else 0,
                       **{f"share_gaps_{b}": float(np.mean(lb == b)) for b in inj.LENGTH_BINS},
                       **{f"share_cells_{b}": float(L[lb == b].sum() / L.sum()) for b in inj.LENGTH_BINS}))
GL = pd.DataFrame(rows_len); GL.to_csv(OUT / "gap_lengths.csv", index=False)
GM = pd.DataFrame(rows_m)
(OUT / "gap_model.json").write_text(GM.round(6).to_json(orient="records", indent=1), encoding="utf-8")
GM.drop(columns=["sim_starts"]).round(4).T
""")

md(r"""
## 2. Source stretches (guide §11; D27, D29b)
Target groups: the four communities CN01–CN04 (disjoint; their union is the region). A **source stretch** of a group is
a maximal run of hours with Magg = 1 for that community (every non-EX member M = 1 or not installed; not a G, B or C
hour; D20). **Eligible cells**: members with M = 1 in those hours. Development seeds use only 2014–2017 (D29b); the
test-seed numbers (2014–2022) are shown for reference. Cells to inject = rate × eligible cells.
""")

code(r"""
rows_s, ELIG = [], {}
for k in VARS:
    f = FL[k]
    for g in ["Total", *inj.GROUPS]:
        j = vs.AGGS.index(g); rows = vs.aggregate_rows(g, f["EX"]); mg = f["Magg"][j]
        el = inj.eligible_cells(f["M"], mg, rows)
        el_dev = el & INJ_HOURS[None, :]
        if g != "Total":
            ELIG[(k, g)] = (rows, el_dev)
        st, ln = runs_of(mg & INJ_HOURS)
        r = dict(variable=k, group=g, members=len(rows), stretches_dev=len(ln), hours_dev=int((mg & INJ_HOURS).sum()),
                 hours_all_years=int(mg.sum()), stretch_len_p50_dev=float(np.median(ln)) if len(ln) else 0,
                 stretch_len_max_dev=int(ln.max()) if len(ln) else 0,
                 hours_dev_in_stretches_ge_24h=int(ln[ln >= 24].sum()), eligible_cells_dev=int(el_dev.sum()),
                 eligible_cells_all_years=int(el.sum()))
        for rate in inj.RATES:
            r[f"inject_cells_dev_{rate:.3f}"] = int(round(rate * el_dev.sum()))
        rows_s.append(r)
SS = pd.DataFrame(rows_s); SS.to_csv(OUT / "source_stretches.csv", index=False)
CHECKS["communities_partition_region"] = bool(sum(len(vs.MEMBER_ROWS[g]) for g in inj.GROUPS) == len(vs.MEMBER_ROWS["Total"]))
SS[SS.group != "Total"].groupby("variable")[["hours_dev", "eligible_cells_dev"] + [c for c in SS if c.startswith("inject_cells")]].sum()
""")

md(r"""
## 3. Injection, development seed 100 (D27, D29a)
Per variable and community, a NumPy generator seeded with (seed, variable, community) draws one event sequence until
8 % of the eligible cells are injected; the 0.5 % and 2 % masks are its shortest prefixes that reach their targets, so
0.5 % ⊂ 2 % ⊂ 8 % (D29a). With probability p_sim an event is simultaneous (every eligible member of the community over
the hours); otherwise one member, a length from the building gap lengths and a uniform start where it fits. Events
never overlap; a length that fits nowhere is redrawn and counted. A **gap** is one contiguous injected run in one
building column (D29c).
""")

code(r"""
def rng_for(seed, k, g):
    return np.random.default_rng(np.random.SeedSequence([seed, VARS.index(k), inj.GROUPS.index(g)]))

MASK, EV, rows_i = {}, [], []
for k in VARS:
    full = {r: np.zeros((len(BN), NT), bool) for r in inj.RATES}
    for g in inj.GROUPS:
        rows, el = ELIG[(k, g)]
        masks, ev, info = inj.inject_nested(rng_for(SMOKE_SEED, k, g), el, inj.RATES, MODEL[k])
        CHECKS[f"{k}_{g}_nested"] = bool((masks[0.005] <= masks[0.02]).all() and (masks[0.02] <= masks[0.08]).all())
        CHECKS[f"{k}_{g}_inside_eligible_and_dev_years"] = bool((masks[0.08] <= el).all() and not masks[0.08][:, ~INJ_HOURS].any())
        for r in inj.RATES:
            full[r][rows] |= masks[r]
            m = masks[r]; sel = [e for e in ev if e["first_rate"] <= r]
            rows_i.append(dict(seed=SMOKE_SEED, variable=k, group=g, rate=r, eligible=info["eligible"],
                               target=info["targets"][r], injected=int(m.sum()),
                               realised_rate=m.sum() / info["eligible"] if info["eligible"] else np.nan,
                               reached=info["reached"][r], events=len(sel),
                               simultaneous=sum(e["kind"] == "simultaneous" for e in sel),
                               redraws=max([e["redraws_so_far"] for e in sel], default=0)))
        for e in ev:
            EV.append(dict(seed=SMOKE_SEED, variable=k, group=g, order=e["order"], first_rate=e["first_rate"], kind=e["kind"],
                           building=BN[rows[e["member"]]] if e["member"] >= 0 else "all",
                           start=GRID[e["start"]].strftime("%Y-%m-%d %H:00"), start_idx=e["start"], length=e["length"],
                           cells=e["cells"], cum_cells=e["cum_cells"]))
    for r in inj.RATES:
        MASK[(k, r)] = full[r]
EVD = pd.DataFrame(EV); EVD.to_csv(OUT / "smoke_events.csv.gz", index=False, compression="gzip")
INJ = pd.DataFrame(rows_i); INJ.to_csv(OUT / "smoke_injection.csv", index=False)
MASK_SHA = {f"{k}_{r}": hashlib.sha256(np.packbits(m).tobytes()).hexdigest() for (k, r), m in MASK.items()}
CHECKS["all_targets_reached"] = bool(INJ.reached.all())
INJ_VR = INJ.groupby(["variable", "rate"])[["eligible", "target", "injected", "events", "simultaneous", "redraws"]].sum()
INJ_VR["realised_rate"] = INJ_VR.injected / INJ_VR.eligible
INJ_VR
""")

md(r"""
## 4. Gaps and hard-case tags (D29c)
Tags per gap (not exclusive): **peak** (covers the building's highest M = 1 hour of a calendar day it touches),
**holiday** (an hour on a US federal holiday; pandas `USFederalHolidayCalendar`, the guide §8 fallback),
**season edge** (an hour in March, April, October or November). Targeted placement is considered only if a tag has
fewer than 200 gaps per seed; that is decided on the development seeds (not here: one seed).
""")

code(r"""
HOL, SE = inj.holiday_hours(), inj.season_edge_hours()
GAPS, PEAK, rows_gl, rows_hc = {}, {}, [], []
for k in VARS:
    PEAK[k] = inj.daily_peak(RAW[k][BN_ROWS], FL[k]["M"])
    for r in inj.RATES:
        g = inj.hard_case_tags(inj.gap_runs(MASK[(k, r)]), PEAK[k], HOL, SE)
        GAPS[(k, r)] = g
        for b in inj.LENGTH_BINS:
            sel = g.length_bin == b
            rows_gl.append(dict(seed=SMOKE_SEED, variable=k, rate=r, length_bin=b, gaps=int(sel.sum()), cells=int(g.length[sel].sum())))
        rows_hc.append(dict(seed=SMOKE_SEED, variable=k, rate=r, gaps=len(g), peak=int(g.peak.sum()), holiday=int(g.holiday.sum()),
                            season_edge=int(g.season_edge.sum()), none=int((~g.peak & ~g.holiday & ~g.season_edge).sum())))
        CHECKS[f"{k}_{r}_gap_cells_equal_mask"] = bool(g.length.sum() == MASK[(k, r)].sum())
GLD = pd.DataFrame(rows_gl); GLD.to_csv(OUT / "smoke_gap_lengths.csv", index=False)
HC = pd.DataFrame(rows_hc)
for t in ("peak", "holiday", "season_edge"):
    HC[f"{t}_below_200"] = HC[t] < 200
HC.to_csv(OUT / "smoke_hard_case_counts.csv", index=False)
print(GLD.pivot_table(index=["variable", "rate"], columns="length_bin", values="gaps").to_string())
HC
""")

md(r"""
## 5. Cleaners on the injected data, seed 100 (guide §11; Eq. 13; D29d)
Each cleaner runs on the whole raw building matrix of the variable (2014–2022) with the injected cells emptied.
**Fill error** FE = |filled − true| / scale per cell, with scale = mean |r_t − r_{t−168}| over the building's M = 1 pairs
in 2014–2016 (Eq. 7; all years if none). FE is summarised (mean, median) on the **common cells**: the injected cells
filled by all three filling cleaners (C-lin, C-snaive, C-HEEW) in buildings with a scale (D29d). Coverage (share of
injected cells filled) per cleaner. Because C-lin fills only gaps ≤ 3 h, the common cells are in gaps ≤ 3 h; for
information, FE is also given on the cells filled by both C-snaive and C-HEEW (`cell_set = snaive_heew_info`).
C-HEEW's −1 output (HEEW's "no value") is read as deleted (D29). **False-outlier rate** = share of the M = 1 cells that
are not injected and that the cleaner deletes or replaces (all years; also 2014–2017). C0 and C-BDG2 do not fill:
only their false-outlier rate and removals are reported.
""")

code(r"""
def scales(raw_b, M):
    import warnings
    v = np.where(M, raw_b, np.nan)
    d = np.abs(v[:, 168:] - v[:, :-168])
    early = (YEAR[168:] <= 2016)[None, :]
    with warnings.catch_warnings():                  # buildings without M = 1 pairs: NaN scale, no fill error
        warnings.simplefilter("ignore", RuntimeWarning)
        s = np.nanmean(np.where(early, d, np.nan), axis=1)
        s_all = np.nanmean(d, axis=1)
    return np.where(np.isfinite(s) & (s > 0), s, np.where(np.isfinite(s_all) & (s_all > 0), s_all, np.nan))

FILLERS = ("C-lin", "C-snaive", "C-HEEW")
rows_cov, rows_fe, rows_tag, rows_fo = [], [], [], []
for k in VARS:
    raw_b = RAW[k][BN_ROWS]; M = FL[k]["M"]
    with np.errstate(all="ignore"):
        sc = scales(raw_b, M)
    for r in inj.RATES:
        mask = MASK[(k, r)]
        ii, tt = np.nonzero(mask)
        truth = raw_b[ii, tt]
        g = GAPS[(k, r)]
        lenmap = np.zeros(mask.shape, np.int32); tagmap = {t: np.zeros(mask.shape, bool) for t in ("peak", "holiday", "season_edge")}
        for row, s0, L, pk, hd, se in g[["row", "start", "length", "peak", "holiday", "season_edge"]].itertuples(index=False):
            lenmap[row, s0:s0 + L] = L
            for t, v in (("peak", pk), ("holiday", hd), ("season_edge", se)):
                if v:
                    tagmap[t][row, s0:s0 + L] = True
        lbin = inj.length_bin(lenmap[ii, tt]); tags = {t: m_[ii, tt] for t, m_ in tagmap.items()}
        ok_sc = np.isfinite(sc[ii])
        raw_inj = raw_b.copy(); raw_inj[mask] = np.nan
        true_meas = M & ~mask
        fill, err = {}, {}
        for name in cl.CLEANERS:
            t1 = time.time()
            y, changed = cl.run(name, raw_inj, k)
            fill[name] = y[ii, tt]
            with np.errstate(invalid="ignore"):
                err[name] = np.abs(fill[name] - truth) / sc[ii]
            deleted = changed & np.isnan(y); replaced = changed & ~np.isnan(y)
            for scope, sel_t in (("2014-2022", np.ones(NT, bool)), ("2014-2017", INJ_HOURS)):
                tm = true_meas & sel_t[None, :]
                rows_fo.append(dict(seed=SMOKE_SEED, variable=k, rate=r, cleaner=name, years=scope,
                                    true_measured_cells=int(tm.sum()), deleted=int((deleted & tm).sum()),
                                    replaced=int((replaced & tm).sum()),
                                    false_outlier_rate=float((changed & tm).sum() / tm.sum()) if tm.sum() else np.nan,
                                    buildings_affected=int((changed & tm).any(1).sum()),
                                    removals_all_cells_with_value=int(deleted[:, sel_t].sum())))
            filled = ~np.isnan(fill[name])
            rows_cov.append(dict(seed=SMOKE_SEED, variable=k, rate=r, cleaner=name, injected=int(mask.sum()),
                                 filled=int(filled.sum()), coverage=float(filled.mean()) if len(filled) else np.nan,
                                 **{f"coverage_{b}": float(filled[lbin == b].mean()) if (lbin == b).any() else np.nan for b in inj.LENGTH_BINS},
                                 runtime_s=round(time.time() - t1, 1)))
            del y, changed, deleted, replaced
            print(k, r, name, round(time.time() - t1), "s", flush=True)
        common = ok_sc & np.logical_and.reduce([~np.isnan(fill[n]) for n in FILLERS])
        info2 = ok_sc & ~np.isnan(fill["C-snaive"]) & ~np.isnan(fill["C-HEEW"])
        for cell_set, base in (("common_all_fillers", common), ("snaive_heew_info", info2)):
            for name in FILLERS if cell_set == "common_all_fillers" else ("C-snaive", "C-HEEW"):
                for b in ("all", *inj.LENGTH_BINS):
                    sel = base & ((lbin == b) if b != "all" else True)
                    e = err[name][sel]
                    rows_fe.append(dict(seed=SMOKE_SEED, variable=k, rate=r, cell_set=cell_set, cleaner=name, length_bin=b,
                                        cells=int(sel.sum()), FE_mean=float(e.mean()) if len(e) else np.nan,
                                        FE_median=float(np.median(e)) if len(e) else np.nan))
                if cell_set == "common_all_fillers":
                    for t in ("peak", "holiday", "season_edge"):
                        sel = base & tags[t]
                        e = err[name][sel]
                        rows_tag.append(dict(seed=SMOKE_SEED, variable=k, rate=r, cleaner=name, tag=t,
                                             gaps=int(GAPS[(k, r)][t].sum()), cells=int(sel.sum()),
                                             FE_mean=float(e.mean()) if len(e) else np.nan,
                                             FE_median=float(np.median(e)) if len(e) else np.nan))
COV = pd.DataFrame(rows_cov); COV.to_csv(OUT / "smoke_coverage.csv", index=False)
FE = pd.DataFrame(rows_fe); FE.to_csv(OUT / "smoke_fill_error.csv", index=False)
FT = pd.DataFrame(rows_tag); FT.to_csv(OUT / "smoke_fill_error_by_tag.csv", index=False)
FO = pd.DataFrame(rows_fo); FO.to_csv(OUT / "smoke_false_outliers.csv", index=False)
CHECKS["C0_fills_nothing"] = bool((COV[COV.cleaner == "C0"].filled == 0).all())
CHECKS["C-BDG2_fills_nothing"] = bool((COV[COV.cleaner == "C-BDG2"].filled == 0).all())
CHECKS["fill_only_cleaners_change_no_value"] = bool((FO[FO.cleaner.isin(["C0", "C-lin", "C-snaive"])][["deleted", "replaced"]] == 0).all().all())
CHECKS["C-BDG2_replaces_nothing"] = bool((FO[FO.cleaner == "C-BDG2"].replaced == 0).all())
print(COV.pivot_table(index=["variable", "rate"], columns="cleaner", values="coverage").round(4).to_string())
print(FE[(FE.cell_set == "common_all_fillers")].pivot_table(index=["variable", "rate", "length_bin"], columns="cleaner",
      values=["FE_median", "FE_mean"]).round(3).to_string())
print(FO[FO.years == "2014-2022"].pivot_table(index=["variable", "rate"], columns="cleaner", values="false_outlier_rate").round(5).to_string())
""")

md(r"""
## 6. Summary and checks
""")

code(r"""
S = dict(notebook="NB3_injection (smoke test)", python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
         archive_sha256=ARCHIVE_SHA256, runtime_s=round(time.time() - T0, 1), seeds_run=[SMOKE_SEED], test_seeds_run=[],
         injection_years=[Y0, Y1], rates=list(inj.RATES), mask_sha256=MASK_SHA, checks=CHECKS,
         gap_model=GM.drop(columns=["sim_starts"]).round(6).to_dict("records"),
         injection=INJ_VR.reset_index().to_dict("records"), hard_case_counts=HC.to_dict("records"))
(OUT / "summary.json").write_text(json.dumps(S, indent=1, default=float), encoding="utf-8")
assert all(CHECKS.values()), {k: v for k, v in CHECKS.items() if not v}
print("NB3 smoke test done;", len(CHECKS), "checks true; runtime", round(time.time() - T0), "s")
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3",
                                                                "language": "python"}})
path = REPO / "notebooks" / "NB3_injection.ipynb"
nbf.write(nb, path)
print("wrote", path.relative_to(REPO), len(cells), "cells")
