"""Generate notebooks/NB3_injection.ipynb (NB3: injection benchmark, guide §11). Edit this file, never the notebook.

This version: the development seeds 100-104 end to end (injection in 2014-2017 only), with the measures of D31
(valid-reading removal rate, VRR), D32 (fill error as main results A and B; truth > 0; PV daytime; realised rates)
and D33 (holiday tag: targeted placement only where the holiday gaps pooled over the development seeds are < 200),
and the pooled results (mean and s.d. over seeds). Test seeds 0-9 are never run here (D08). Design: D27 as accepted
with D29.

Run (from the repository root; about 1.5 h, mostly C-BDG2 on 60 injected matrices):
  python -E -P -X utf8 tools/make_nb3_injection.py
  python -E -P -X utf8 -m jupyter nbconvert --to notebook --execute --inplace notebooks/NB3_injection.ipynb --ExecutePreprocessor.timeout=14400
Needs data/versions/ from NB2 (flags, V2 r5_outlier).
"""
from pathlib import Path

import nbformat as nbf

REPO = Path(__file__).resolve().parents[1]
cells = []

# Seed-100 mask hashes of the smoke run (commit 2add930); the development run must reproduce them.
SMOKE_MASK_SHA = {
    "E_0.005": "7188cb36f5ba9ca02215c6a0ff45918b3c546bee2bbd3597e083e6e72cecfcde",
    "E_0.02": "81446d6ad6495c420a8ecf18ece9263c26fe162594bbe6293e5ad74541a35cc7",
    "E_0.08": "722e1278ef14f2b71242f0fb0ca0351a1e859557185a60a06831f730bce1e6eb",
    "PV_0.005": "962d7c9ef69d1d94230d07895bd1158db3c989bfacfce87a0ea360c69f7e5d5a",
    "PV_0.02": "d2e7b6d63e50a9bee06344fe9046645d577155f0ff457dae5d489a19bfdc827f",
    "PV_0.08": "66ae19511c3ce8f9d22378435087414f616cb24b6d5b79f421bd1b41d35dff57",
    "C_0.005": "7eb58aacf93714f6c46fd1e6cd6503015975d8224db3d781195371c523c63c8e",
    "C_0.02": "d7bb8bab28ba7d45c7d307215c9c56d6ee1b77e1546d8a2df74f8b0189c4c28f",
    "C_0.08": "fb5b4e701d9005e67aacbfa69f015c9960a0b31ab826343adc8f04d51d7fea4f",
    "H_0.005": "c62b158c480cf083faf0810ccaa79868d4a47c093b5a4ed217dbffbda869b3df",
    "H_0.02": "40bd8eca69b878e7d97f651acab902c6ed8532dcbb74c5ce1e28fe22fb69ec5b",
    "H_0.08": "ad5b06dbab05991f5f3fd5e00fd8feccbdccb8f51065851cb2b18ed74f41e60b",
}


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip("\n")))


md(r"""
# NB3 — Injection benchmark, development seeds 100–104

Guide §11 (injection protocol), §12 (FE, VRR), Eq. 13; D08 (test seeds run once), D14 (C-HEEW), D23 and D28 (C-BDG2,
no guard), D27 as accepted with D29 (nested masks, development years, hard-case tags), D31 (valid-reading removal rate,
VRR), D32 (fill error: main results A and B, truth > 0, PV daytime, realised rates), D33 (holiday tag: targeted
placement rule).

**Scope of this run:** development seeds **100–104**, all four variables (Electricity, PV, Cooling, Heat), the four
communities, the rates 0.5 %, 2 % and 8 %, the five cleaners. Development seeds inject in **2014–2017 only** (D29b).
**Test seeds 0–9 are not run.** Results are pooled over the five seeds (mean and s.d.). Stop for review afterwards.

**Inputs:** `data/raw/HEEW-20250912/` (archive SHA-256 `6e206eec…2726`); `data/versions/flags/` (m, M, Magg, EX; G, B,
C hours) and `data/versions/V2/` (R5 mask) from NB2.
**Outputs:** `results/nb3_injection/`: `gap_lengths.csv`, `gap_model.json`, `source_stretches.csv`, `pv_daytime.csv`,
`dev_events.csv.gz`, `dev_injection.csv`, `dev_gap_lengths.csv`, `dev_hard_case_counts.csv`, `dev_holiday_decision.csv`,
`dev_holiday_targeted.csv`, `dev_coverage.csv`, `dev_fill_error.csv`, `dev_fill_error_by_tag.csv`, `dev_vrr.csv`,
`dev_pooled_injection.csv`, `dev_pooled_coverage.csv`, `dev_pooled_fill_error.csv`, `dev_pooled_fill_error_by_tag.csv`,
`dev_pooled_vrr.csv`, `summary.json`.
""")

code(r"""
import hashlib, json, math, platform, sys, time, warnings
from pathlib import Path
import numpy as np, pandas as pd

REPO = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "CLAUDE.md").exists())
sys.path.insert(0, str(REPO / "src"))
from heew_io import load_energy, BN, BN_ROWS, GRID, NT, YEAR, ARCHIVE_SHA256, runs_of
import versions as vs, injection as inj, cleaners as cl

OUT = REPO / "results" / "nb3_injection"; OUT.mkdir(parents=True, exist_ok=True)
T0 = time.time(); CHECKS = {}
SEEDS = list(inj.DEV_SEEDS)
assert not set(SEEDS) & set(inj.TEST_SEEDS)                                  # D08: no test seed here
Y0, Y1 = inj.DEV_YEARS                                                       # D29b: 2014-2017
INJ_HOURS = (YEAR >= Y0) & (YEAR <= Y1)
YEAR_SCOPES = (("2014-2022", np.ones(NT, bool)), ("2014-2017", INJ_HOURS))
RAW = load_energy("raw")
VARS = ["E", "PV", "C", "H"]
FL = {k: vs.load_version("flags", k) for k in VARS}
R5 = {k: vs.load_version("V2", k)["r5_outlier"] for k in VARS}
HR = vs.load_version("flags", "hourly"); GBC = HR["G"] | HR["B"] | HR["C"]
RAW_B = {k: RAW[k][BN_ROWS] for k in VARS}
SMOKE_MASK_SHA = __SMOKE_MASK_SHA__
print("archive", ARCHIVE_SHA256[:12], "| development seeds", SEEDS, "| injection years", Y0, "-", Y1,
      "| test seeds NOT run")
""".replace("__SMOKE_MASK_SHA__", repr(SMOKE_MASK_SHA)))

md(r"""
## 1. Gap generator: empirical gap lengths and p_sim (D27)
A **building gap** is an interior run of raw-missing cells (empty or ≤ −0.01) between the building's first and last
valid raw reading. A **campus-wide episode** of a variable is a run of hours where ≥ 50 % of the active buildings are
raw-missing in that variable (the G rule of D15 applied to the variable). **p_sim** = campus-wide episodes /
(campus-wide episodes + building gaps that touch no campus-wide hour): the share of gap *events* that are simultaneous.
**Sampling:** a building event draws its length uniformly from the list of solo building-gap lengths (so with their
empirical frequencies); a simultaneous event draws from the list of campus-wide episode lengths.
""")

code(r"""
MODEL, rows_len, rows_m = {}, [], []
for k in VARS:
    m = inj.gap_model(RAW_B[k]); MODEL[k] = m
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
## 2. Source stretches and eligible cells (guide §11; D27, D29b)
Target groups: the four communities CN01–CN04 (disjoint; their union is the region). A **source stretch** of a group is
a maximal run of hours with Magg = 1 for that community. **Eligible cells**: members with M = 1 in those hours,
restricted to 2014–2017 for the development seeds (D29b). Cells to inject = rate × eligible cells.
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
## 3. Reference cells (VRR, D31), PV daytime (D32), scales (Eq. 7), hard-case calendars (D29c)
- **Reference cells** (D31): the valid raw readings, M = 1 or code 3, minus R5 cells, minus G, B and C hours; in each
  run also minus the injected cells. Split into the M = 1 part and the code-3 part.
- **PV daytime** (D32): the (month, hour) pairs where ≥ 50 % of the M = 1 PV cells of 2014–2016 are > 0 (a
  measured-PV climatology; training years of the development fold only).
- **Scale** of FE (Eq. 7, 13): mean |r_t − r_{t−168}| over the building's M = 1 pairs in 2014–2016 (all years if none).
""")

code(r"""
REF, REF_M1, REF_C3 = {}, {}, {}
for k in VARS:
    REF[k] = vs.reference_cells(FL[k]["M"], FL[k]["m"], R5[k], GBC)
    REF_M1[k] = REF[k] & FL[k]["M"]; REF_C3[k] = REF[k] & (FL[k]["m"] == 3)
    CHECKS[f"{k}_reference_is_M1_plus_code3"] = bool((REF_M1[k] | REF_C3[k]).sum() == REF[k].sum() and not (REF_M1[k] & REF_C3[k]).any())

sel = FL["PV"]["M"] & (YEAR <= 2016)[None, :]
pos = (RAW_B["PV"] > 0) & sel
hh, mm = np.asarray(GRID.hour), np.asarray(GRID.month)
share = np.full((12, 24), np.nan)
for mo in range(1, 13):
    for h in range(24):
        t = (mm == mo) & (hh == h)
        n = sel[:, t].sum()
        share[mo - 1, h] = pos[:, t].sum() / n if n else np.nan
DAY_MH = share >= 0.5
DAY = DAY_MH[mm - 1, hh]
PVD = pd.DataFrame([dict(month=mo, hour=h, share_positive=share[mo - 1, h], daytime=bool(DAY_MH[mo - 1, h]))
                    for mo in range(1, 13) for h in range(24)])
PVD.to_csv(OUT / "pv_daytime.csv", index=False)
print("PV daytime hours per day, by month:", DAY_MH.sum(1).tolist(), "| share of all hours:", round(DAY.mean(), 4))

def scales(raw_b, M):
    v = np.where(M, raw_b, np.nan)
    d = np.abs(v[:, 168:] - v[:, :-168])
    early = (YEAR[168:] <= 2016)[None, :]
    with warnings.catch_warnings():                  # buildings without M = 1 pairs: NaN scale, no fill error
        warnings.simplefilter("ignore", RuntimeWarning)
        s = np.nanmean(np.where(early, d, np.nan), axis=1)
        s_all = np.nanmean(d, axis=1)
    return np.where(np.isfinite(s) & (s > 0), s, np.where(np.isfinite(s_all) & (s_all > 0), s_all, np.nan))

with np.errstate(all="ignore"):
    SCALE = {k: scales(RAW_B[k], FL[k]["M"]) for k in VARS}
HOL, SE = inj.holiday_hours(), inj.season_edge_hours()
PEAK = {k: inj.daily_peak(RAW_B[k], FL[k]["M"]) for k in VARS}
pd.DataFrame([dict(variable=k, reference_cells=int(REF[k].sum()), M1=int(REF_M1[k].sum()), code3=int(REF_C3[k].sum()),
                   buildings_with_scale=int(np.isfinite(SCALE[k]).sum())) for k in VARS])
""")

md(r"""
## 4. Injection, development seeds 100–104 (D27, D29a)
Per seed, variable and community, a NumPy generator seeded with (seed, variable, community) draws one event sequence
until 8 % of the eligible cells are injected; the 0.5 % and 2 % masks are its shortest prefixes that reach their
targets, so 0.5 % ⊂ 2 % ⊂ 8 % (D29a). A **gap** is one contiguous injected run in one building column (D29c), tagged
peak, holiday and season edge. The realised rate (injected / eligible) is reported next to the nominal one (D32).
Seed 100 must reproduce the masks of the smoke run (commit 2add930).
""")

code(r"""
def rng_for(seed, k, g):
    return np.random.default_rng(np.random.SeedSequence([seed, VARS.index(k), inj.GROUPS.index(g)]))

GAPS, EV, rows_i, rows_gl, rows_hc, MASK_SHA = {}, [], [], [], [], {}
for seed in SEEDS:
    t1 = time.time()
    for k in VARS:
        full = {r: np.zeros((len(BN), NT), bool) for r in inj.RATES}
        for g in inj.GROUPS:
            rows, el = ELIG[(k, g)]
            masks, ev, info = inj.inject_nested(rng_for(seed, k, g), el, inj.RATES, MODEL[k])
            CHECKS[f"s{seed}_{k}_{g}_nested"] = bool((masks[0.005] <= masks[0.02]).all() and (masks[0.02] <= masks[0.08]).all())
            CHECKS[f"s{seed}_{k}_{g}_inside_eligible_and_dev_years"] = bool((masks[0.08] <= el).all() and not masks[0.08][:, ~INJ_HOURS].any())
            for r in inj.RATES:
                full[r][rows] |= masks[r]
                m = masks[r]; sel_ev = [e for e in ev if e["first_rate"] <= r]
                rows_i.append(dict(seed=seed, variable=k, group=g, rate=r, eligible=info["eligible"],
                                   target=info["targets"][r], injected=int(m.sum()),
                                   realised_rate=m.sum() / info["eligible"] if info["eligible"] else np.nan,
                                   reached=info["reached"][r], events=len(sel_ev),
                                   simultaneous=sum(e["kind"] == "simultaneous" for e in sel_ev),
                                   redraws=max([e["redraws_so_far"] for e in sel_ev], default=0)))
            for e in ev:
                EV.append(dict(seed=seed, variable=k, group=g, order=e["order"], first_rate=e["first_rate"], kind=e["kind"],
                               building=BN[rows[e["member"]]] if e["member"] >= 0 else "all",
                               start=GRID[e["start"]].strftime("%Y-%m-%d %H:00"), start_idx=e["start"], length=e["length"],
                               cells=e["cells"], cum_cells=e["cum_cells"]))
        for r in inj.RATES:
            MASK_SHA[f"s{seed}_{k}_{r}"] = hashlib.sha256(np.packbits(full[r]).tobytes()).hexdigest()
            gp = inj.hard_case_tags(inj.gap_runs(full[r]), PEAK[k], HOL, SE)
            GAPS[(seed, k, r)] = gp
            CHECKS[f"s{seed}_{k}_{r}_gap_cells_equal_mask"] = bool(gp.length.sum() == full[r].sum())
            CHECKS[f"s{seed}_{k}_{r}_gaps_rebuild_mask"] = bool(np.array_equal(inj.mask_from_gaps(gp, full[r].shape), full[r]))
            for b in inj.LENGTH_BINS:
                sb = gp.length_bin == b
                rows_gl.append(dict(seed=seed, variable=k, rate=r, length_bin=b, gaps=int(sb.sum()), cells=int(gp.length[sb].sum())))
            rows_hc.append(dict(seed=seed, variable=k, rate=r, gaps=len(gp), peak=int(gp.peak.sum()), holiday=int(gp.holiday.sum()),
                                season_edge=int(gp.season_edge.sum()), none=int((~gp.peak & ~gp.holiday & ~gp.season_edge).sum())))
        del full
    print("seed", seed, "injected in", round(time.time() - t1), "s", flush=True)
for key, h in SMOKE_MASK_SHA.items():
    CHECKS[f"s100_{key}_reproduces_smoke_run"] = MASK_SHA[f"s100_{key}"] == h
pd.DataFrame(EV).to_csv(OUT / "dev_events.csv.gz", index=False, compression="gzip")
INJ = pd.DataFrame(rows_i); INJ.to_csv(OUT / "dev_injection.csv", index=False)
pd.DataFrame(rows_gl).to_csv(OUT / "dev_gap_lengths.csv", index=False)
HC = pd.DataFrame(rows_hc); HC.to_csv(OUT / "dev_hard_case_counts.csv", index=False)
CHECKS["all_targets_reached"] = bool(INJ.reached.all())
IV = INJ.groupby(["seed", "variable", "rate"])[["eligible", "injected"]].sum().reset_index()
IV["realised_rate"] = IV.injected / IV.eligible
PI = IV.groupby(["variable", "rate"]).agg(eligible=("eligible", "first"), injected_mean=("injected", "mean"),
                                          realised_rate_mean=("realised_rate", "mean"), realised_rate_sd=("realised_rate", "std"),
                                          realised_rate_min=("realised_rate", "min"), realised_rate_max=("realised_rate", "max")).reset_index()
PI.to_csv(OUT / "dev_pooled_injection.csv", index=False)
PI
""")

md(r"""
## 5. Holiday tag: pooled counts and the targeted-placement decision (D33)
Rule (D33, stated before the run): pool the holiday-tagged gaps over the five development seeds. A (variable, rate)
pair with ≥ 200 pooled holiday gaps gets no targeted placement. A pair with fewer gets targeted placement for the
holiday tag only: for each seed, extra building gaps covering a holiday hour are added to a copy of the main mask until
the seed has 40 holiday gaps (40 × 5 = 200; `src/injection.py::inject_targeted`). The copy is used only for the
holiday tag's fill error and gap count; every other result comes from the main masks.
""")

code(r"""
HD = HC.groupby(["variable", "rate"])[["gaps", "peak", "holiday", "season_edge"]].sum().reset_index()
HD["holiday_pooled_ge_200"] = HD.holiday >= inj.HOLIDAY_GAPS_POOLED_MIN
HD["targeted_placement"] = ~HD.holiday_pooled_ge_200
HD.to_csv(OUT / "dev_holiday_decision.csv", index=False)
TARGETED = [(k, r) for k, r, t in HD[["variable", "rate", "targeted_placement"]].itertuples(index=False) if t]
print("targeted placement for the holiday tag:", TARGETED or "none")
HD
""")

md(r"""
## 6. Cleaners and measures, per seed (guide §11; Eq. 13; D29d, D31, D32)
Each cleaner runs on the whole raw building matrix of the variable (2014–2022) with the injected cells emptied.
- **Fill error** FE = |filled − true| / scale per cell (Eq. 13). **Main result A** (short gaps): C-lin, C-snaive and
  C-HEEW on the cells all three filled (bins 1 h, 2–3 h). **Main result B** (all gaps): C-snaive and C-HEEW on the
  cells both filled (bins 1, 2–3, 4–24, > 24 h). Only buildings with a scale. Each on all cells, on cells with truth
  > 0, and for PV also on daytime cells (D32). Mean and median per seed; coverage (share of injected cells filled)
  per cleaner. C-HEEW's −1 output is read as deleted (D29).
- **VRR** (D31): the share of reference cells (not injected) that the cleaner deletes or replaces, in total and split
  into M = 1 and code-3 cells; all years and 2014–2017. Every cleaner.
- **Holiday, targeted** (D33): for the pairs of §5, the filling cleaners also run on the main mask plus the extra
  holiday gaps; FE on the holiday-tagged gaps of that matrix.
""")

code(r"""
FILLERS = ("C-lin", "C-snaive", "C-HEEW")
RESULTS = {"A": (("C-lin", "C-snaive", "C-HEEW"), ("all", "1", "2-3")),
           "B": (("C-snaive", "C-HEEW"), ("all", *inj.LENGTH_BINS))}
TAGS = ("peak", "holiday", "season_edge")
YEAR_SCOPES = (("2014-2022", np.ones(NT, bool)), ("2014-2017", INJ_HOURS))

def cell_maps(g, shape):
    lenmap = np.zeros(shape, np.int32); tagmap = {t: np.zeros(shape, bool) for t in TAGS}
    for row, s0, L, pk, hd, se in g[["row", "start", "length", "peak", "holiday", "season_edge"]].itertuples(index=False):
        lenmap[row, s0:s0 + L] = L
        for t, v in (("peak", pk), ("holiday", hd), ("season_edge", se)):
            if v:
                tagmap[t][row, s0:s0 + L] = True
    return lenmap, tagmap

def score(seed, k, r, g, names, placement):
    raw_b, M, sc = RAW_B[k], FL[k]["M"], SCALE[k]
    mask = inj.mask_from_gaps(g, raw_b.shape)
    ii, tt = np.nonzero(mask)
    truth = raw_b[ii, tt]
    lenmap, tagmap = cell_maps(g, raw_b.shape)
    lbin = inj.length_bin(lenmap[ii, tt]); tags = {t: m_[ii, tt] for t, m_ in tagmap.items()}
    ok_sc = np.isfinite(sc[ii])
    raw_inj = raw_b.copy(); raw_inj[mask] = np.nan
    ref = REF[k] & ~mask
    fill, cov, vrr = {}, [], []
    for name in names:
        t1 = time.time()
        y, changed = cl.run(name, raw_inj, k)
        fill[name] = y[ii, tt]
        if placement == "main":
            deleted = changed & np.isnan(y); replaced = changed & ~np.isnan(y)
            for years, st in YEAR_SCOPES:
                rf = ref & st[None, :]; r1 = rf & REF_M1[k]; r3 = rf & REF_C3[k]
                n, n1, n3 = int(rf.sum()), int(r1.sum()), int(r3.sum())
                c, c1, c3 = int((changed & rf).sum()), int((changed & r1).sum()), int((changed & r3).sum())
                vrr.append(dict(seed=seed, variable=k, rate=r, cleaner=name, years=years, reference_cells=n,
                                reference_M1=n1, reference_code3=n3, deleted=int((deleted & rf).sum()),
                                replaced=int((replaced & rf).sum()), changed=c, changed_M1=c1, changed_code3=c3,
                                VRR=c / n if n else np.nan, VRR_M1=c1 / n1 if n1 else np.nan, VRR_code3=c3 / n3 if n3 else np.nan,
                                buildings_affected=int((changed & rf).any(1).sum())))
            del deleted, replaced
        filled = ~np.isnan(fill[name])
        cov.append(dict(seed=seed, variable=k, rate=r, placement=placement, cleaner=name, injected=int(mask.sum()),
                        filled=int(filled.sum()), coverage=float(filled.mean()) if len(filled) else np.nan,
                        **{f"coverage_{b}": float(filled[lbin == b].mean()) if (lbin == b).any() else np.nan for b in inj.LENGTH_BINS},
                        runtime_s=round(time.time() - t1, 1)))
        del y, changed
    subsets = {"all": np.ones(len(truth), bool), "truth_pos": truth > 0}
    if k == "PV":
        subsets["daytime"] = DAY[tt]
    fe, fet = [], []
    with np.errstate(invalid="ignore"):
        err = {n: np.abs(fill[n] - truth) / sc[ii] for n in fill if n in FILLERS}
    for res, (rnames, bins) in RESULTS.items():
        if not set(rnames) <= set(fill):
            continue
        base = ok_sc & np.logical_and.reduce([~np.isnan(fill[n]) for n in rnames])
        for sub, sm in subsets.items():
            for n in rnames:
                if placement == "main":
                    for b in bins:
                        sel = base & sm & ((lbin == b) if b != "all" else True)
                        e = err[n][sel]
                        fe.append(dict(seed=seed, variable=k, rate=r, result=res, subset=sub, cleaner=n, length_bin=b,
                                       cells=int(sel.sum()), FE_mean=float(e.mean()) if len(e) else np.nan,
                                       FE_median=float(np.median(e)) if len(e) else np.nan))
                for t in (TAGS if placement == "main" else ("holiday",)):
                    sel = base & sm & tags[t]
                    e = err[n][sel]
                    fet.append(dict(seed=seed, variable=k, rate=r, placement=placement, result=res, subset=sub, cleaner=n,
                                    tag=t, gaps=int(g[t].sum()), cells=int(sel.sum()),
                                    FE_mean=float(e.mean()) if len(e) else np.nan,
                                    FE_median=float(np.median(e)) if len(e) else np.nan))
    return cov, vrr, fe, fet
""")

code(r"""
R_COV, R_VRR, R_FE, R_FET, R_TGT = [], [], [], [], []
for seed in SEEDS:
    t_seed = time.time()
    for k in VARS:
        for r in inj.RATES:
            g = GAPS[(seed, k, r)]
            cov, vrr, fe, fet = score(seed, k, r, g, cl.CLEANERS, "main")
            R_COV += cov; R_VRR += vrr; R_FE += fe; R_FET += fet
            if (k, r) in TARGETED:
                need = inj.HOLIDAY_GAPS_PER_SEED - int(g.holiday.sum())
                rng = np.random.default_rng(np.random.SeedSequence([seed, VARS.index(k), 10 + inj.RATES.index(r)]))
                base_mask = inj.mask_from_gaps(g, RAW_B[k].shape)
                extra, ev, info = inj.inject_targeted(rng, [ELIG[(k, gg)] for gg in inj.GROUPS], base_mask, MODEL[k], HOL, need)
                g2 = inj.hard_case_tags(inj.gap_runs(base_mask | extra), PEAK[k], HOL, SE)
                ge = inj.gap_runs(extra)
                CHECKS[f"s{seed}_{k}_{r}_targeted_reached"] = bool(info["reached"])
                CHECKS[f"s{seed}_{k}_{r}_targeted_inside_eligible_dev_years"] = bool(
                    not extra[:, ~INJ_HOURS].any() and not (extra & base_mask).any()
                    and all((extra[rows] <= el).all() for rows, el in (ELIG[(k, gg)] for gg in inj.GROUPS)))
                CHECKS[f"s{seed}_{k}_{r}_targeted_own_gaps"] = bool(len(g2) == len(g) + len(ge))
                R_TGT.append(dict(seed=seed, variable=k, rate=r, holiday_gaps_main=int(g.holiday.sum()), needed=max(need, 0),
                                  extra_gaps=len(ge), extra_cells=int(extra.sum()), redraws=info["redraws"],
                                  holiday_gaps_targeted_matrix=int(g2.holiday.sum()),
                                  rate_targeted_matrix=(base_mask | extra).sum() / sum(ELIG[(k, gg)][1].sum() for gg in inj.GROUPS)))
                cov, _, _, fet = score(seed, k, r, g2, FILLERS, "holiday_targeted")
                R_COV += cov; R_FET += fet
            print(seed, k, r, "done", flush=True)
    print("seed", seed, "cleaned and scored in", round(time.time() - t_seed), "s", flush=True)
COV = pd.DataFrame(R_COV); COV.to_csv(OUT / "dev_coverage.csv", index=False)
VRR = pd.DataFrame(R_VRR); VRR.to_csv(OUT / "dev_vrr.csv", index=False)
FE = pd.DataFrame(R_FE); FE.to_csv(OUT / "dev_fill_error.csv", index=False)
FET = pd.DataFrame(R_FET); FET.to_csv(OUT / "dev_fill_error_by_tag.csv", index=False)
TGT = pd.DataFrame(R_TGT, columns=["seed", "variable", "rate", "holiday_gaps_main", "needed", "extra_gaps", "extra_cells",
                                   "redraws", "holiday_gaps_targeted_matrix", "rate_targeted_matrix"])
TGT.to_csv(OUT / "dev_holiday_targeted.csv", index=False)
main = COV[COV.placement == "main"]
CHECKS["C0_fills_nothing"] = bool((main[main.cleaner == "C0"].filled == 0).all())
CHECKS["C-BDG2_fills_nothing"] = bool((main[main.cleaner == "C-BDG2"].filled == 0).all())
CHECKS["fill_only_cleaners_change_no_valid_reading"] = bool((VRR[VRR.cleaner.isin(["C0", "C-lin", "C-snaive"])].changed == 0).all())
CHECKS["C-BDG2_replaces_nothing"] = bool((VRR[VRR.cleaner == "C-BDG2"].replaced == 0).all())
CHECKS["VRR_split_adds_up"] = bool((VRR.changed == VRR.changed_M1 + VRR.changed_code3).all())
CHECKS["targeted_each_seed_ge_40_holiday_gaps"] = bool((TGT.holiday_gaps_targeted_matrix >= inj.HOLIDAY_GAPS_PER_SEED).all())
CHECKS["targeted_pooled_holiday_ge_200"] = bool(len(SEEDS) < len(inj.DEV_SEEDS) or TGT.empty or (TGT.groupby(["variable", "rate"]).holiday_gaps_targeted_matrix.sum() >= inj.HOLIDAY_GAPS_POOLED_MIN).all())
print("runtime so far", round(time.time() - T0), "s")
""")

md(r"""
## 7. Pooled over the development seeds (mean and s.d. over seeds 100–104)
For each quantity the per-seed value is computed first (e.g. FE mean and FE median over the cells of that seed);
the table gives the mean and the sample s.d. of the five per-seed values, and the number of seeds with cells.
""")

code(r"""
def pool(df, keys, vals):
    g = df.groupby(keys)
    out = g[vals].agg(["mean", "std"])
    out.columns = [f"{v}_{s}" for v, s in out.columns]
    out["seeds"] = g[vals[0]].count()
    return out.reset_index()

PFE = pool(FE, ["variable", "rate", "result", "subset", "cleaner", "length_bin"], ["FE_mean", "FE_median", "cells"])
PFE.to_csv(OUT / "dev_pooled_fill_error.csv", index=False)
PFET = pool(FET, ["variable", "rate", "placement", "result", "subset", "cleaner", "tag"], ["FE_mean", "FE_median", "cells", "gaps"])
PFET.to_csv(OUT / "dev_pooled_fill_error_by_tag.csv", index=False)
PCOV = pool(COV, ["variable", "rate", "placement", "cleaner"], ["coverage", *[f"coverage_{b}" for b in inj.LENGTH_BINS], "injected"])
PCOV.to_csv(OUT / "dev_pooled_coverage.csv", index=False)
PVRR = pool(VRR, ["variable", "rate", "cleaner", "years"], ["VRR", "VRR_M1", "VRR_code3", "changed", "reference_cells"])
PVRR.to_csv(OUT / "dev_pooled_vrr.csv", index=False)

def pm(m, s, d=3):
    return f"{m:.{d}f} ± {s:.{d}f}" if np.isfinite(m) else "–"

for res in ("A", "B"):
    x = PFE[(PFE.rate == 0.08) & (PFE.result == res)]
    x = x.assign(cell=[pm(a, b) for a, b in zip(x.FE_mean_mean, x.FE_mean_std)])
    print(f"\nMain result {res}, 8 %, FE mean (mean ± s.d. over seeds)")
    print(x.pivot_table(index=["variable", "subset", "length_bin"], columns="cleaner", values="cell", aggfunc="first").to_string())
x = PVRR[PVRR.years == "2014-2022"]
x = x.assign(cell=[f"{a:.5f} / {b:.5f} / {c:.4f}" for a, b, c in zip(x.VRR_mean, x.VRR_M1_mean, x.VRR_code3_mean)])
print("\nVRR, all years, mean over seeds (total / M = 1 / code 3)")
print(x.pivot_table(index=["variable", "rate"], columns="cleaner", values="cell", aggfunc="first").to_string())
""")

md(r"""
## 8. Summary and checks
""")

code(r"""
S = dict(notebook="NB3_injection (development seeds)", python=platform.python_version(), numpy=np.__version__,
         pandas=pd.__version__, archive_sha256=ARCHIVE_SHA256, runtime_s=round(time.time() - T0, 1), seeds_run=SEEDS,
         test_seeds_run=[], injection_years=[Y0, Y1], rates=list(inj.RATES), mask_sha256=MASK_SHA,
         holiday_targeted=[dict(variable=k, rate=r) for k, r in TARGETED],
         pv_daytime_hours_per_month=DAY_MH.sum(1).tolist(), checks=CHECKS,
         gap_model=GM.drop(columns=["sim_starts"]).round(6).to_dict("records"),
         injection=PI.to_dict("records"), holiday_decision=HD.to_dict("records"))
(OUT / "summary.json").write_text(json.dumps(S, indent=1, default=float), encoding="utf-8")
assert all(CHECKS.values()), {k: v for k, v in CHECKS.items() if not v}
print("NB3 development seeds done;", len(CHECKS), "checks true; runtime", round(time.time() - T0), "s")
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3",
                                                                "language": "python"}})
path = REPO / "notebooks" / "NB3_injection.ipynb"
nbf.write(nb, path)
print("wrote", path.relative_to(REPO), len(cells), "cells")
