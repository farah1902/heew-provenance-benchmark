# Research guide: hidden curation in a public energy dataset and its effect on forecasting benchmarks

`docs/research_guide.md` is the master spec (playbook phase P2). Every later phase follows it. Any deviation is recorded in `docs/decisions.md` and tagged `[guide deviation]`.

**Status:** v1.16 (2026-12-12): v1.15 with D58 (two test folds instead of five, A: train 2014–2017, test 2018–2019; B: train 2014–2019, test 2020–2022; scores per fold and per test year; for every model; reason: compute only) in §8 and §17, and D58 items 2–3 (LightGBM V3 control without search: V1's configuration, one seed; LightGBM V0–V2 test refits with seeds 0–1) in §8. v1.15 (2026-12-12): v1.14 with D56 (the symmetric decomposition is the headline: training and input effects are the averages of the two orders and sum exactly to the version effect; the one-order versions and the interaction are also reported; deep models decomposed on the test folds only) in §7 and §12. v1.14 (2026-12-12): v1.13 with D53 (version effect = training effect + input effect, from predictions with swapped inputs; the §12 row renamed and the decomposition pre-stated; the §7 input-only control is part of it) in §7 and §12, and D54 ("lowest" and "tied" in a row: Wilcoxon signed-rank across series, Holm within the row family; ≤ 5 series "not tested") in §12; D51 (seasonal naives and LightGBM frozen for the test folds) and D52 (Ridge α grid 1e-5 … 1e5) are recorded in `decisions.md`. v1.13 (2026-12-08): v1.12 with D49 amended (20 configurations for both deep models kept) and D50 (every deep fit runs 1,000 steps and predicts with the weights of its best validation check) in §8. v1.12 (2026-12-07): v1.11 with D49 (deep models: N-HiTS at both horizons, PatchTST day-ahead only; their search runs at building level and the aggregates reuse the building-level configuration; a fixed 1,000-step budget, results labelled "budget-capped") in §8, §15 and §18. v1.11 (2026-12-06): v1.10 with D48 (a series whose MASE scale is 0 is left out and counted; $\mathcal{E}^{\text{del-col}}$ reported as coverage first and scored only on cells with a positive raw reading; Heat and Cooling also scored on truth > 0 cells; PV: daytime nMAE stays the headline, MASE on all cells "includes night zeros" as the secondary row) in Eq. 7, §7 and §12. v1.10 (2026-12-06): v1.9 with D47 (V1–V3 keep the valid raw readings of code 4 cells; the "code 4 history → NaN" rule is withdrawn; $\mathcal{E}^{\text{del-col}}$ is scored for V1–V3-trained models and reported for V0 as a coverage result) in §5, §7, §8 and §12. v1.9 (2026-12-06): v1.8 with D41 (R5 unchanged; candidate gross-fault rules rejected; BN139 sensitivity pre-stated for NB5) in §15, D42 (MSTL + AutoETS dropped; Ridge is the classical baseline) in §8 and §15, and D43 (series universe per fold; E^del split into E^del-col and E^del-cell) in §7, §8 and §12. v1.8 (2026-12-06): v1.7 with D36 (NB3 settings 1–14 frozen before the test seeds; main result B also split by C-HEEW fill method; C-HEEW's VRR on code-3 cells is close to circular on HEEW) in §11. v1.7 (2026-12-06): v1.6 with D34 (every model, whatever its training version, is scored on $\mathcal{E}^{\text{rep}}$ and $\mathcal{E}^{\text{del}}$ against the raw value) in §2, §7 and §12, and D35 (one PV daytime definition, the NB3 climatology, also for the PV nMAE of Eq. 7) in §6, §11 and §12. v1.6 (2026-12-05): v1.5 with D30 (evaluation set $\mathcal{E}^{\text{rep}}$; H2 split into (a) top 1 % and (b) replaced readings) in §2, §7 and §12, D31 (the valid-reading removal rate VRR replaces the false-outlier rate) in §11, §12, §16 and §17, D32 (fill error as main results A and B; truth > 0; PV daytime; realised rates) in §11 and §12, and D33 (holiday tag: targeted placement rule) in §11. v1.5 (2026-12-05): v1.4 with D28 (C-BDG2 without the MAD guard; D24 superseded) in §7 and §11, and D29 (NB3: nested masks, development seeds inject in 2014–2017 only, hard cases as tags, fill error on common cells) in §11. v1.4 (2026-12-05): v1.3 with D23 (C-BDG2 and V3 = BDG2's released cleaning, S-H-ESD outliers only), D24 (MAD guard for near-constant columns), D25 (how the C-BDG2 gate is checked) and D26 (region totals: V0 vs V2 on Magg) applied in §3, §7 and the §11 cleaner table. v1.3 (2026-12-05): v1.2 with D19 (gap hours G leave the truth set; C is not assigned to G hours), D20 (excluded members EX in aggregates; aggregate truth Magg; the V1 aggregate fold rule), D21 (R5 unchanged) and D22 (V3 = BDG2's cleaning as coded, C-BDG2) applied in §5, §6 (Eq. 2, Eq. 3c) and §7. v1.2 (2026-12-05): v1.1 with the definition of an active building (D15) and the campus-dip flag C (D17) applied in §5, §6 (Eq. 2, Eq. 3c) and §7 (data-version and evaluation-set tables). v1.1 (2026-12-05): v1.0 (2026-12-04) with D15 (boundary-hour flag B) and D16 (fill-method groups, H1b) applied in §2, §5, §6 and §10. Phase P0 (audit) and P1 (topic choice) are complete. Sources: `HEEW_audit.md` (the audit), `HEEW_verdict.md` (the go/no-go decision) and the topic discussion in the project.

---

## 1. Summary

**Pitch.** Public energy datasets are often released after their authors have cleaned them: missing values are filled in and outliers are replaced. Forecasting papers then rank models on these files as if every value had been measured. HEEW (Dong et al., *Scientific Data* 2025) is unusual: it publishes the raw data and the cleaning code alongside the cleaned files, and that code reproduces the cleaned files exactly. This gives a cell-level record of which values were measured and which were created or deleted by the authors. We use that record to measure how much a dataset's own cleaning changes forecasting accuracy and model rankings. We then test whether the effect carries over by applying the same cleaning to a second dataset.

**Core idea.** Each cleaning intervention (filling, replacing a value, deleting readings into a "not installed" placeholder, recomputing aggregates) leaves synthetic or missing values at a different level of the building hierarchy and in a different part of the load distribution. As a result, the same models can be ranked differently depending on which version of the data they are trained on and which cells they are scored on.

**Contributions** (each must be supported by the results before it goes into the paper):
- **C1 Provenance.** An exact, cell-level record of what was changed between HEEW's raw and published files (the provenance mask), organised as a typology of interventions. Released together with a corrected, documented version of the data (working name **HEEW-R**).
- **C2 Controlled measurement.** A factorial experiment that separates two effects. *Evaluation contamination* means scoring a model on values that were filled in. *Training contamination* means training a model on cleaned data. We measure both by variable, hierarchy level and load regime, including peaks.
- **C3 Ranking stability.** Statistical tests of whether model rankings and pairwise conclusions change between data versions.
- **C4 Cleaning as a treatment.** A test of transfer. The HEEW cleaning and alternative cleanings are applied to (a) gaps injected into HEEW's measured stretches, where the true values are known, and (b) the raw files of a second dataset, BDG2.
- **C5 Protocol.** An evaluation and reporting protocol for energy forecasting benchmarks that takes the provenance mask into account, as a short checklist.

**Working title.** *When the benchmark is partly synthetic: how dataset curation changes building-load forecasting results.*
Alternative: *Hidden curation: quantifying the effect of dataset cleaning on energy forecasting benchmarks.*

---

## 2. Problem, research questions, hypotheses

**Problem.** Studies of missing data in energy forecasting delete values at random from a complete series, then measure the damage. Examples are Hussain et al. 2025 (*Electronics*) and Lee et al. 2024 (*Energy*). Nobody has measured what a real author's cleaning of a published benchmark does to forecasting results, because the exact positions of the curated cells were not available. Our audit found that this cannot be fixed by guessing. Rules that look for the patterns of filled-in values reach a precision of 0.08–0.53 and a recall of 0.42–0.56 (audit §5.7). The raw data and the code are what make the mask exact.

**Research questions.**
- **RQ1.** How much of HEEW is not measured, and where is it concentrated? (By intervention type, variable, hierarchy level, year and load regime.)
- **RQ2 (evaluation contamination).** Does scoring forecasts on curated cells make models look more accurate than they are on measured cells? By how much, and for which horizons, variables and levels?
- **RQ3 (training contamination).** Does training on the published cleaned data change accuracy on measured cells, especially at peaks, compared with training on raw data with problem values masked?
- **RQ4 (ranking).** Do model rankings and pairwise significance conclusions change between data versions?
- **RQ5 (transfer).** Do the effects found in RQ2–RQ4 appear when the same cleaning is applied (a) to gaps injected where the true values are known, and (b) to a second dataset's raw files?

**Hypotheses.** Each is stated with the direction we expect and what would falsify it. A null result is reported, never hidden.
- **H1 (inflation, interpolated fills).** For the same model, series and horizon, forecast error on *interpolated* filled cells is lower than on measured cells in the same month and hour bins. The ratio (Eq. 9) is below 1. We expect a stronger effect at h = 1 than at day-ahead, because interpolated values are averages of neighbouring values. *Falsified if* the matched ratio is ≥ 1, or its 95% CI includes 1, for the majority of series. (D16)
  - $\mathcal{E}^{\text{fill}}$ is split with `results/nb1_provenance/fill_labels.npz` into (a) interpolated from ±1 h, (b) interpolated from ±24/168/720 h and (c) random draw. R is reported for each group and for all filled cells together. H1 applies to (a) and (b).
- **H1b (random draws).** Filled cells whose value was drawn at random from elsewhere in the same column (group c; 37–48% of filled cells, F13) have R > 1. *Falsified if* the 95% CI of R includes 1 or lies below it. (D16)
- **H2 (peak suppression; D30).** The 5×Q75 rule replaced 129,018 genuine raw readings (audit §10). Models trained on V0 under-predict, compared with models trained on V1 or V2:
  - **(a)** the top 1% of $M=1$ cells ($\mathcal{P}_{0.99}$, Eq. 10);
  - **(b)** the $\mathcal{E}^{\text{rep}}$ cells: the replaced readings themselves, scored against the raw value (§7). This is the direct test of the replaced peaks. Every model, whatever its training version (V0–V3), is scored on this set against the raw value (D34).

  Both are tested. Expected: a larger negative bias (PE, Eq. 10) for V0-trained models on each set. *Falsified if*, on the set tested, the error difference between the training versions is not significant (DM test, Holm-corrected).
- **H3 (localised instability).** Rankings are stable where the curated share is small and unstable where it is large.
  - *Small:* region electricity, 0.68% of energy filled in (audit §5.4).
  - *Large:* building-level cooling and heat, and CN04 PV (36.7%).

  Expected: Kendall τ ≥ 0.9 at region electricity, and lower τ at the high-share series. *Falsified if* τ shows no relation to the curated share. This is tested with a rank correlation across series.
- **H4 (transfer).** When gaps are injected and the HEEW cleaning is applied, H1 and H2 hold with the same sign, both in HEEW and in BDG2. *Falsified if* the signs differ in BDG2.

**Expected null (stated in advance).** At region level, aggregated electricity may show no ranking change. We report that as a result: it tells benchmark users at which level the curation matters.

---

## 3. Data inventory and verified quirks (from P0)

**Primary dataset: HEEW** (figshare doi:10.6084/m9.figshare.28425647; paper doi:10.1038/s41597-025-06010-8; code github.com/hanjiang98/HEEW-dataset, commit 3d8575f).
- **Archive audited:** `HEEW-20250912.zip`, 244,469,660 bytes, SHA-256 `6e206eec75566888b80e29cb254fd3214ac16b8675099c2f493a2dcab9032726`.
- **Contents:** two folders, `cleaned data/` and `raw data/`, each with 153 CSV files (152 energy files and 1 weather file). Every file has 78,888 hourly rows from 2014-01-01 00:00 to 2022-12-31 23:00, in Arizona local standard time with no DST.
- **Hierarchy:** 147 buildings (BN001–BN147) feed 4 communities, which feed the region:
  - CN01 = BN001–011
  - CN02 = BN012–036
  - CN03 = BN037–136
  - CN04 = BN137–147
- **Variables:**
  - Electricity [kW], PV [kW], Cooling [Ton], Heat [mmBTU]
  - Total Energy [mmBTU] and Emission [t], both derived
  - Weather: T [°F], dew point [°F], RH [%], wind speed and gust [mph], station pressure [inHg], precipitation [in]

**Quirk table** (all numbers come from `HEEW_audit.md`; the section is given in brackets):

| Quirk | Where | Count | Evidence |
|---|---|---|---|
| Filled-in cells (from an empty cell, from the −0.01 code, or a replaced value) | 147 BN × E/PV/C/H | 205,125 cells (E 49,932; PV 16,228; C 81,068; H 57,897) | §5.1 |
| Raw readings above 5×Q75 replaced by filled-in values | E/PV/C/H | 129,018 (E 15,098; PV 15,143; C 44,087; H 54,690) | §5.1, §10 |
| Real readings set to "not installed" (−1) | 44 columns | Cooling 142,974 positive readings (17 BN); Heat 151,738 (25 BN) | §5.2 |
| Cause of the deletions: Q75 = 0 makes the threshold 0, then the all-zero rule sets the column to −1 | 37 of 44 columns | | §5.2 |
| Zero runs of ≥ 24 h inside active Electricity | 102 BN | 583 runs, 284,760 h; BN110–113 read 0 from 2019-08-01 to 2022-03-28 | §3.4 |
| Two placeholder codes | −1 in E/PV/C/H; 0 in Total Energy/Emission | 459,333 rows | §3.2 |
| Aggregates are sums of buildings, not measured totals | CN, Total | Buildings = 37.9% of measured region PV, 88.7% of cooling, 82.3% of heat; E drifts from 88% (2014) to 112% (2022) | §6.4 |
| Hours where the region series is mostly synthetic | Region E | 19 hours with > 50% filled; 2021-05-18 19:00 → 05-19 09:00 has every building raw-empty | §5.4 |
| Filled-in cells concentrated in time | E | 14,091 (2021) and 14,755 (2022) vs ≤ 4,988 in earlier years | §5.3 |
| CRAC stage described in the paper but not applied | code | Published files reproduced exactly without it | §5.8 |
| Emission is a deterministic function: (TE·1000/3.41 − own PV)·0.5428/1000 | all | Fits 147 of 147 buildings | §7.2 |
| Weather | KPHX via Weather Underground; station pressure; T = 0 °F for 15 h; no irradiance | | §8 |
| Paper's record count and file count | | 11,987,328 = 152 × 78,864 (one day short); 153 files, not 152 | Claims 1, 3 |

**Second dataset: BDG2** (Miller et al., *Scientific Data* 7:368, 2020; doi:10.1038/s41597-020-00712-x).
- **Size:** 3,053 meters in 1,636 non-residential buildings at 19 sites, hourly, 2016–2017.
- **Versions:** raw and cleaned. The released cleaned files (Zenodo v1.0) **remove** S-H-ESD outliers only (set to NaN; nothing is filled); zeros are kept. BDG2's cleaning notebook in the release (notebook 10) also removes zero runs longer than 24 h and every zero reading on electricity meters; the released files do not show these steps (F25, F26, D23). The release README says only “cleaned meter data based on several filtering steps”; the BDG2 paper's description was not re-read for v1.4.
- **To check in P3:** licence, exact repository version and hash, and which sites have electricity and chilled water.

---

## 4. Corrections to earlier plans and claims

Keep this table up to date throughout the project.

| Plan item or claim | Problem found | Fix |
|---|---|---|
| HEEW paper: two-stage cleaning (TCCA + CRAC) | CRAC is never applied; the published files equal the TCCA output plus aggregation | Describe the published files as "TCCA output"; cite audit §5.8 |
| HEEW paper: missing and abnormal rates are 0% | Rates are 0% only because cells were filled in; 236,678 negative emission cells remain | Report provenance, not "0% missing" |
| HEEW paper: emissions use a PV offset shared across buildings | Each building subtracts only its own PV | Exclude Emission as a target (D04) |
| HEEW paper: weather from the NWS, sea-level pressure | Weather Underground KPHX; the pressure is station pressure | Rename the column; cite the source correctly |
| External summary (pasted text): the mask can be "approximated" | The mask is exact from the raw/cleaned diff; approximation is unreliable (precision 0.08–0.53) | State "exact" and cite §5.7 |
| External summary: "almost no dataset releases raw and cleaned versions" | BDG2 does, but it removes values rather than filling them in | Claim instead: raw + cleaned + code that reproduces the cleaned files exactly, with filling |
| Idea 3 (carbon-aware cooling) | Not pursued now | Kept for a follow-up paper |

---

## 5. Typology of curation interventions

The provenance code is $m_{s,t}$ for series $s$ at hour $t$. Codes 0–6 are computed exactly, cell by cell, from raw vs published files (audit §5). Codes Z, A and W are flags that we add.

| Code | Type | Family | Level | Measurable signature | Observed example |
|---|---|---|---|---|---|
| 0 | Unchanged measurement | M (measured) | BN | published = raw, raw valid | most cells |
| 1 | Filled from an empty cell | S (synthetic) | BN | raw empty → number | 2021-05-18 19:00 – 05-19 09:00: region 100% synthetic for 15 h; all 147 BN empty in 14 of them (F15) |
| 2 | Filled from the −0.01 code | S | BN | raw ≤ −0.01 → number | E 28,734 cells |
| 3 | Replaced value | S | BN | raw valid ≠ published | BN144 PV: 14,135 h replaced |
| 4 | Real reading deleted to −1 | D (deleted) | BN | raw ≥ 0 → −1 | BN106 Cooling: 10,012 positive h, max 525.6 Ton |
| 5 | Placeholder over an empty cell | P (placeholder) | BN | raw empty, leading run → −1 | late-starting buildings |
| 6 | Placeholder over the −0.01 code | P | BN | raw −0.01 column → −1 | 7.6 M PV cells |
| Z | Zero run of ≥ 24 h inside an active period | Q (questionable) | BN | exact 0 for ≥ 24 h between positive values | BN110–113, 23,289 h |
| G | Campus-wide gap hour | Q (questionable) | BN (all variables); CN, Total | ≥ 50% of active BN raw-missing in Electricity (Eq. 3b) | 2021-05-18 19:00 – 05-19 09:00 (15 h, K1; F15) |
| B | Boundary hour of a campus-wide gap | Q (questionable) | BN (all variables); CN, Total | hour within ±1 h of a campus-wide gap hour (≥ 50% of active BN raw-missing in Electricity; Eq. 3b) that is not itself a gap hour | 2021-05-18 18:00: valid raw sum 5,353 kW vs 22,178 kW an hour earlier (F15) |
| C | Campus-dip hour | Q (questionable) | BN (all variables); CN, Total | valid raw Electricity sum > 50% below the same hour one week earlier and > 50% below the larger neighbouring hour; not B, not G (Eq. 3c, D19) | 2017-12-22 20:00: 22,079 → 5,426 → 21,360 kW, no building missing (F20) |
| EX | Excluded member | D (deleted) | BN; membership of CN, Total | published column entirely −1 although the raw column has valid readings (whole-column code-4 deletions, F14); left out of every aggregate (D20) | BN106 Cooling (10,012 positive h deleted) |
| A | Aggregate built from members that include S or D cells | derived | CN, Total | share φ (Eq. 4) > 0 | CN04 PV: φ = 36.7% of energy |
| W | Weather filled or impossible value | S/Q | region | raw empty → filled; T = RH = Td = 0 | 2015-08-31 22:00 onwards |

The families are **M** measured, **S** synthetic, **D** deleted, **P** placeholder and **Q** questionable. Only M cells not flagged Z, G, B or C count as truth (Eq. 2; D19). G, B and C cells stay in the files with their flag; individual partial readings are not identified. The aggregates (CN01–CN04, Total) are missing at B and C hours in V1, V2 and V3; V0 stays exactly as published (D15, D17, D18). EX buildings are left out of every aggregate sum and membership check in V1–V3, as in V0; at building level V1–V3 keep their valid raw readings, scored as $\mathcal{E}^{\text{del-col}}$ (D20, D47). Code 4 cells keep their valid raw reading in V1–V3, as code 3 cells do (D47). An aggregate hour is truth (Magg) when every non-EX member has M = 1 or is NI, not all members are NI, and the hour is not G, B or C (D20). C hours are *questionable* (a recording artefact or a real outage), never "wrong".

---

## 6. Notation and preprocessing equations

**Notation.**
- $r_{s,t}$: raw value; $p_{s,t}$: published value; $x_{s,t}$: value in the data version being used.
- $\mathcal{S}$: series; $\mathcal{C}_c$: the members of community $c$.
- $h$: forecast horizon; $\hat{x}_{s,t|t-h}$: forecast.

**(1) Raw validity**
$$v_{s,t} = \mathbb{1}\left[r_{s,t}\ \text{is numeric} \wedge r_{s,t} > -0.01 \wedge r_{s,t} < 10^{7}\right]$$
The $10^{7}$ cap removes sentinel values such as 1.29e36 (audit §6.4).

**(2) Measured truth indicator**
$$M_{s,t} = \mathbb{1}\left[m_{s,t}=0\right]\cdot\left(1-Z_{s,t}\right)\cdot\left(1-G_{t}\right)\cdot\left(1-B_{t}\right)\cdot\left(1-C_{t}\right)$$
$G_t$, $B_t$ and $C_t$ are the campus-wide gap, boundary-hour and campus-dip flags (Eq. 3b, 3c; D15, D17, D19).

**(3) Zero-run flag**
$Z_{s,t}=1$ if $t$ lies in a maximal run of $x=0$ with length $\ge L_Z$ that falls strictly between the series' first and last positive values. Defaults: $L_Z = 24$ h for Electricity; for Cooling and Heat, flag only (seasonal zeros are plausible).

**(3b) Campus-wide gap and boundary-hour flags** (D15)
$$G_t=\mathbb{1}\left[\,\left|\{b\in\mathcal{A}_t: r^{E}_{b,t}\ \text{empty or}\le -0.01\}\right| \ge 0.5\,|\mathcal{A}_t|\,\right],\qquad B_t=\mathbb{1}\left[\,G_t=0\ \wedge\ \max(G_{t-1},G_{t+1})=1\,\right]$$
$\mathcal{A}_t$ is the set of buildings active at hour $t$: $t$ lies between the building's first and last valid raw Electricity reading ($-0.01 < r < 10^{7}$). $B_t$ applies to every building cell (all variables) and every aggregate at hour $t$.

**(3c) Campus-dip flag** (D17, D19)
$$S_t=\sum_{b} r^{E}_{b,t}\,v^{E}_{b,t},\qquad C_t=\mathbb{1}\left[\,S_t<0.5\,S_{t-168}\ \wedge\ S_t<0.5\max(S_{t-1},S_{t+1})\ \wedge\ B_t=0\ \wedge\ G_t=0\,\right]$$
$S_t$ is the region's valid raw Electricity sum (Eq. 1; empty cells, codes and −1 left out). Like $B_t$, $C_t$ applies to every building cell and every aggregate at hour $t$.

**(4) Curated share of an aggregate**
$$\varphi^{c}_t=\frac{\sum_{s\in\mathcal{C}_c}|p_{s,t}|\,\mathbb{1}[m_{s,t}\in\{1,2,3\}]}{\sum_{s\in\mathcal{C}_c}|p_{s,t}|}$$
Placeholders count as 0.

**(5) HEEW cleaning (TCCA), as implemented** (used as a treatment in §11)
$$\theta_s=\mu\,Q_{0.75}(x_s),\quad \mu=5;\qquad x_{s,t}\leftarrow \text{NaN}\ \text{if}\ x_{s,t}>\theta_s$$
$$\tilde{x}_{s,t}=\frac{1}{2}\left(x_{s,t-k^*}+x_{s,t+k^*}\right),\quad k^*=\min\{k\in(1,24,168,720): x_{s,t\pm k}\ \text{valid}\}$$
If no pair exists, $\tilde{x}_{s,t}$ is one valid value of the column sampled with seed 77. Columns where $\operatorname{isclose}(x_s,0)$ holds everywhere are set to −1. The exact order of operations follows `energy_data_cleaning.py` and is recorded in `docs/methods.md`.

**(6) Aggregation in the published files**
$$p_{c,t}=\sum_{s\in\mathcal{C}_c}\max(p_{s,t},0)$$
The aggregate is set to −1 if every member is −1.

**(7) Error metrics on an evaluation set $\mathcal{E}$**
$$\text{MAE}_{\mathcal{E}}=\frac{1}{|\mathcal{E}|}\sum_{(s,t)\in\mathcal{E}}|y_{s,t}-\hat{x}_{s,t|t-h}|,\qquad \text{MASE}_{\mathcal{E}}=\frac{\text{MAE}_{\mathcal{E}}}{\frac{1}{|\mathcal{T}^{M}|}\sum_{t\in\mathcal{T}^{M}}|r_{s,t}-r_{s,t-168}|}$$
The MASE scale is computed on measured training cells only ($\mathcal{T}^{M}$), so the scale is identical for every data version. An EX column has no measured cell: its scale uses its valid raw readings in the training years (D47 e). A series whose scale is 0 (every training pair equal) or that has no pair is left out of MASE and counted per fold and variable (D48). Also report RMSE. Never report MAPE (loads near zero). **Rows (D48):** the headline is MASE, median over series, on all cells of the set; for PV, the nMAE normalised by the series' measured p99, daytime hours only (median over series). Secondary rows: Heat and Cooling on the cells with truth > 0 ($\mathcal{E}^{\text{all}}$, $\mathcal{E}^{\text{meas}}$, $\mathcal{E}^{\text{rep}}$); PV, MASE on all cells, labelled "includes night zeros". **Daytime** (D35, one definition everywhere): the (month, hour) pairs where ≥ 50% of the 2014–2016 $M=1$ PV cells are > 0 (the NB3 climatology; `results/nb3_injection/pv_daytime.csv`: 11–15 daytime hours per day, from November–December to May–July).

**(8) Inflation index** (RQ2)
$$I=\frac{\text{MAE}_{\mathcal{E}^{\text{all}}}}{\text{MAE}_{\mathcal{E}^{\text{meas}}}}-1$$
$\mathcal{E}^{\text{all}}$ is scored against published values (what a typical user does). $\mathcal{E}^{\text{meas}}$ is scored against raw values with $M=1$. A negative $I$ means accuracy looks better than it is.

**(9) Matched error ratio** (H1; removes confounding by season and time of day)
$$R=\frac{\sum_{b} w_b\,\text{MAE}_b^{\text{filled}}}{\sum_b w_b\,\text{MAE}_b^{\text{meas}}},\quad b=(\text{series},\text{month},\text{hour}),\ w_b=n_b^{\text{filled}}$$
The same model's errors are compared on filled cells ($m\in\{1,2,3\}$, scored against published values) and on measured cells in the same bin.

**(10) Peak error** (H2)
$$\text{PE}_{q}=\frac{1}{|\mathcal{P}_q|}\sum_{(s,t)\in\mathcal{P}_q}(\hat{x}_{s,t}-r_{s,t}),\qquad \mathcal{P}_q=\{(s,t): M_{s,t}=1,\ r_{s,t}\ge Q_q(r_s^{M})\},\ q=0.99$$
This is a signed bias; report MAE on $\mathcal{P}_q$ as well. Also report the daily peak-hour timing error in hours.

**(11) Ranking agreement** (RQ4)
Kendall $\tau_b$ between model rankings by MASE under two (data version, evaluation set) conditions, computed per series and then summarised. CIs come from a moving-block bootstrap with weekly blocks. Also report top-1 agreement and the number of *significant reversals*: model pairs whose Diebold–Mariano sign flips with Holm-adjusted $p<0.05$ in both conditions.

**(12) Diebold–Mariano test** with the Harvey–Leybourne–Newbold small-sample correction and HAC variance with lag $h-1$:
$$d_t=|e^{A}_t|-|e^{B}_t|$$

**(13) Fill error with known truth** (injection, §11)
$$\text{FE}=\frac{1}{|\mathcal{G}|}\sum_{(s,t)\in\mathcal{G}}|\tilde{x}_{s,t}-r_{s,t}|/\text{scale}_s$$
$\mathcal{G}$ is the set of injected gap cells; the scale is the same as in Eq. 7.

---

## 7. Data versions and evaluation sets

This replaces the playbook's "labelling rules" section.

**Data versions** (the training data a model sees):

| Version | Name | Construction |
|---|---|---|
| **V0** | Published | HEEW cleaned files as released, unchanged (no B or C rule) |
| **V1** | Raw-masked | Raw values. Cells with $v=0$, or $Z=1$ (Electricity and PV), become NaN. Code 4 cells keep their valid raw reading, as code 3 cells do (D47: the earlier "code 4 history → NaN" rule is withdrawn; code 4 cells are valid raw readings, F14). No filling. Aggregates are sums of the non-EX members over hours where every non-EX member is measured or "not installed"; otherwise NaN. EX members (D20) are left out of every aggregate, as in V0, so V0–V3 aggregates measure the same quantity; at building level V1 keeps their valid raw readings (D47). A code 4 cell with its value counts as present in the membership check (D47). Aggregates are also NaN at B and C hours (D15, D17). **Fold rule (D20):** an aggregate enters the V1 training arm of a fold only if ≥ 50% of its training-period hours are present (dev: 2014–2016; test year Y: 2014 to Y−1); otherwise V1 is used at building level only for that aggregate. The Electricity and PV region totals fail it in every fold; at region level the training comparison is V0 vs V2, scored on Magg truth hours (D26). |
| **V2** | HEEW-R (ours) | V1 plus the documented minimal cleaning rules R1–R8 below (R5 and R6 also see the code 4 readings, D47). Aggregates (R7) are built from the non-EX members (D20) and are missing at B and C hours (D15, D17). |
| **V3** | Removal-style (C-BDG2) | V1 with BDG2's released cleaning (D22, D23): S-H-ESD outliers (`max_anoms` = 0.02, `direction` = both), detected on the raw values, → NaN; no zero rules. No guard: near-constant columns are cleaned as in R (D28, which supersedes D24); their rounding sensitivity is reported. Values are removed, never filled. Same code as the NB3 and NB6 C-BDG2 cleaner. Checked against BDG2's released cleaned files before NB4, on the columns the release cleaned: ≥ 99.5% of cells with a raw value agree and ≥ 97% of the release's removals found (D25). A sensitivity check and the bridge to the transfer study. Aggregates as in V1 (missing at B and C hours; EX left out). |

**HEEW-R rules (V2).** Parameters are defaults; any change is recorded as a D-entry.
- **R1.** Empty cells and raw values ≤ −0.01 become *missing* (M̄).
- **R2.** A leading or whole-column missing run becomes *not installed* (NI). NI is a separate code from missing, and from a measured 0 in every column, including derived ones.
- **R3.** A negative value (> −0.01) becomes missing.
- **R4.** Electricity zero runs of ≥ 24 h inside the active period are flagged Z and excluded as targets. They stay in the files with their flag.
- **R5.** Only gross outliers are removed: raw > 10⁷ (sentinels), or > 10 × the series' measured p99.9, checked by eye in NB1. **Real peaks are never replaced.** The rule is applied as written, without exceptions after the eye check (D21).
- **R6.** Gaps of ≤ 3 h are filled by linear interpolation and flagged S. Longer gaps stay missing.
- **R7.** Aggregates are recomputed from members. Every aggregate cell carries a completeness share (Eq. 4 generalised to missing members).
- **R8.** Weather: hours where T, Td and RH are all 0, and pressure = 0, become missing; gaps of ≤ 3 h are interpolated. The pressure column is renamed `StationPressure`.

**Model inputs with missing values (D06).**
- LightGBM uses NaN natively.
- Deep models get seasonal-naive-filled inputs plus a binary mask channel, and the loss is masked to $M=1$ targets.
- This fill is for inputs only. Targets are never filled.

**Evaluation sets** (which cells are scored):

| Set | Cells | Truth |
|---|---|---|
| $\mathcal{E}^{\text{all}}$ | every cell with a published non-placeholder target | published value $p$ |
| $\mathcal{E}^{\text{meas}}$ | $M=1$: cells flagged Z and building cells at G, B and C hours excluded (Eq. 2; D19). Aggregates: Magg = 1 (every non-EX member $M=1$ or NI, not all NI, not a G, B or C hour; D20) | raw value $r$ (= $p$ on these cells) |
| $\mathcal{E}^{\text{fill}}$ | $m\in\{1,2,3\}$ | published value $p$ (for Eq. 9) |
| $\mathcal{P}_{0.99}$ | top 1% of measured cells per series | $r$ |
| $\mathcal{E}^{\text{del-cell}}$ | code 4 cells (real readings deleted in V0) in columns that keep other readings (D43) | $r$, never the published value; every model is scored, whatever its training version (V0, V1, V2, V3) (D34) |
| $\mathcal{E}^{\text{del-col}}$ | EX whole columns (D20, D43) | $r$. Reported as coverage first: per evaluation year and variable, the buildings and cells; for V0 "no series, not forecastable" (D43, D47, D48). Accuracy second, for V1-, V2- and V3-trained models (which hold these series, D47), only on cells with a positive raw reading, with the cell count; "no positive cells" where there is none (D48). Scale: the column's valid raw readings in the training years, since an EX column has no $M=1$ cell (D47 e); a zero scale leaves the column out (D48) |
| $\mathcal{E}^{\text{rep}}$ | code 3 cells (valid raw readings that HEEW replaced) minus the cells R5 removes (D30). Aggregates, through the members: hours where every non-EX member is $M=1$, $\mathcal{E}^{\text{rep}}$ or NI, at least one member is $\mathcal{E}^{\text{rep}}$, and the hour is not G, B or C | $r$ (aggregates: the sum of the members' raw values), never the published value; every model is scored, whatever its training version (V0, V1, V2, V3), as for $\mathcal{E}^{\text{del}}$ (D34); reported separately, never pooled into $\mathcal{E}^{\text{meas}}$ |

**The factorial design** (the core of C2):

| | Scored on $\mathcal{E}^{\text{all}}$ (published targets) | Scored on $\mathcal{E}^{\text{meas}}$ |
|---|---|---|
| **Trained on V0** | What a typical HEEW paper reports | Training contamination only |
| **Trained on V1 / V2** | Evaluation contamination only | Clean reference |

**Controls:**
- **Input-only contamination:** train on V1, but feed V0 inputs (load and weather) at test time. Part of the version-effect decomposition of §12 (D53): with S(A, B) the score of a model trained on A and fed B's inputs, S(V1, V0) − S(V0, V0) is the training effect with V0 inputs and S(V0, V1) − S(V0, V0) the input effect on the V0 model; the headline effects average the two orders (D56).
- **Zero-shot foundation model:** no training on HEEW, so no training contamination. Isolates evaluation contamination. Optional; see §15.

---

## 8. Forecasting setup

This replaces the playbook's "label model and end model" section.

**Targets and scope** (D05):

| Tier | Series | Models |
|---|---|---|
| A | Electricity: 146 BN, 4 CN, region. Cooling: 89–91 BN with data, 4 CN, region. | All models |
| B | Heat: 45 BN, CN03, region. PV: 46 BN, CN03. | Classical, LightGBM, and naive models only |

**Series per fold (D43):** the buildings with a positive valid raw reading in the fold's training years, the same for every version; a comparison uses the series present in all the compared versions. Since D47 the EX buildings of the universe are present in V1–V3 and absent from V0; they enter the V1- and V2-trained models and are scored on $\mathcal{E}^{\text{del-col}}$ (scope V1V2), not in the V0–V1–V2 comparisons. The counts per fold and variable are in `results/nb4_forecast/universe_counts.csv`. The counts in the table above came from the published files, where HEEW's EX columns are −1 (Cooling: 89 buildings with a positive published value, 91 with any value other than −1; Heat 45). The raw files have 102 Cooling and 65 Heat buildings with a positive valid reading (2014–2022).

Excluded:
- **Emission:** deterministic from energy, see D04.
- **CN04 PV and CN02 PV:** too little measured signal. They appear only in RQ1 descriptive statistics.

**Horizons:**
- $h=1$ (rolling one hour ahead).
- Day-ahead: issued at 23:00 for the 24 hours of the next day.

**Exogenous inputs:**
- Calendar: hour, weekday, month, holiday flag (ASU academic calendar if obtainable, otherwise US federal holidays).
- Observed weather, used as a perfect forecast. This is stated as a limitation and applied equally to every model.

**Models** (playbook rule 8: classical + deep + the sub-field's standard tool; MSTL + AutoETS was dropped in D42, too slow per series and issue time):

| Model | Family | Tool |
|---|---|---|
| Seasonal naive, daily and weekly | baseline | own code |
| Ridge regression on calendar + weather + lags (Tao's vanilla benchmark) | classical baseline (D42) | `scikit-learn` |
| LightGBM, global across series | the field's standard tool (the GEPIII winners used GBDTs) | `lightgbm` 4.6.0 (pinned) |
| N-HiTS | deep, MLP; Tier A, h = 1 and day-ahead (D49) | `neuralforecast` 3.0.2 |
| PatchTST | deep, Transformer; Tier A, **day-ahead only** (D49) | `neuralforecast` 3.0.2 |
| Chronos-Bolt, zero-shot (optional control) | pretrained foundation model | `chronos-forecasting` (check the current release) |

**Deep models (D49):**
- PatchTST is not run at $h=1$: compute (38.7 of the 85 projected GPU-hours, F37), and transformers are mainly used for multi-step forecasting.
- Their search runs at building level only, on the fixed 30 % subset. The configuration chosen per (model, variable, horizon, version) is refitted on the variable's aggregates with seeds 0–4; there is no aggregate search. LightGBM and Ridge search their aggregates (D44). This asymmetry is a limitation (§18).
- Every deep fit has the same fixed budget of 1,000 steps in every version, without early stopping; the validation loss on the version's own 2017 targets is checked every 100 steps, and the weights of the check with the lowest loss are restored before predicting (D50; LightGBM likewise predicts with its best round). Per fit, the step with the lowest validation loss and the validation-loss slope over the last 100 steps are recorded; reports give how many fits were still improving, and deep-model results are labelled "budget-capped".

**Splits** (expanding window; two test folds, D58, which supersede the yearly test folds of D07):
- **Development fold:** train 2014–2016, validate on 2017. This is the only fold used for hyperparameter selection.
- **Hyperparameter budget:** equal for every model, 20 configurations each.
- **Test folds (D58):** fold A trains on 2014–2017 and tests on 2018–2019; fold B trains on 2014–2019 and tests on 2020–2022. Every model (naives, Ridge, LightGBM, N-HiTS, PatchTST) and every version uses the same two folds; the series universe of a fold follows D43 on its training years. Scores are reported per fold and per test year (2018, 2019, 2020, 2021, 2022), so no year is lost. They are run **once**, after the design is frozen. Then record "test folds spent" (D08).
- **Why these folds:** the test years still cover COVID (2020) and the years where filled electricity cells are concentrated (2021–2022); the PV and cooling filled cells are mostly in earlier years (audit §5.3), so a single test year would hide them. Two refits instead of five cut the training cost per unit from 30 training-years to 10 (D58; compute only). The cost: a model of fold A predicts 2019 and one of fold B predicts 2021–2022 with one to two more years between training and test than a yearly refit would have.
- **Test-fold refits (D58):** the development fold's selected configuration; LightGBM with the development refit's best iteration as the number of rounds (3,000 cap) and seeds 0–1 (D58 item 3); Ridge and the naives deterministic. LightGBM V3 is a control: no search, V1's selected configuration per (variable, level, horizon), one seed (0), its rounds from one development refit with that configuration; labelled "control: V1 configuration, one seed".

**Seeds:** 5 per stochastic model (0–4), reported as mean ± s.d.

---

## 9. Design diagram

```
                 HEEW raw ──diff── HEEW published ──► provenance mask m, Z, φ   (C1)
                     │                    │
              V1 raw-masked        V0 published         V2 HEEW-R    V3 removal-style
                     └───────┬────────────┴──────────────┬──────────────┘
                             ▼                           ▼
                 models × horizons × folds × seeds (Tier A/B)
                             │
             ┌───────────────┼──────────────────┬──────────────────┐
             ▼               ▼                  ▼                  ▼
        E_all vs E_meas   E_fill (matched)   P_0.99 peaks     rankings + DM
        inflation I (8)   ratio R (9)        bias PE (10)     τ_b, reversals (11-12)
             └───────────────┴─────────┬────────┴──────────────────┘
                                       ▼
         Transfer: injected gaps (HEEW, BDG2) × cleaners → FE (13), I, R, τ   (C4)
                                       ▼
                            Protocol + checklist (C5)
```

---

## 10. Curation-episode catalogue

This replaces the playbook's event catalogue. Each episode gets a figure in NB1 and a row in `results/catalogue/episodes.csv`.

| ID | Episode | Type | Signature | Numbers (audit §) | To check |
|---|---|---|---|---|---|
| K1 | 2021-05-18 19:00 → 05-19 09:00 | 1 at all BN, A; B at the hours next to it | region series 100% synthetic for 15 h; every building raw-empty in 14 of them (126 of 147 at 09:00) | 15 h; all 147 BN empty in 14 h (§5.4; F15) | the fill pattern: offsets used (±24 h 2,012 cells, ±1 h 146, random 13; F15) |
| K2 | 2021-04-21 08:00–09:00; 2016-03-23 16:00 | 1, A | campus-wide gaps | §5.4 | same |
| K3 | BN144 PV replaced | 3 | peaks above 5×Q75 replaced; drives CN04 PV φ = 36.7% | 14,135 h (§5.4, §10) | plot raw vs published |
| K4 | BN106 / BN037 / BN082 Cooling deleted | 4 | Q75 = 0 → whole column −1 | 10,012 h up to 525.6 Ton (BN106); BN037 max 1,307 Ton (§5.2) | are these real loads? Check against CN totals |
| K5 | BN110–113 Electricity zero run | Z | identical 23,289 h run across 4 buildings | 2019-08-01 → 2022-03-28 (§3.4) | meter swap or outage? |
| K6 | BN053 Electricity interior −1 | 4/P | 744 interior −1 cells | §3.2 | |
| K7 | Weather zeros | W | T = Td = RH = 0 | 2015-08-31 22:00 onwards, 15 h (§8) | |
| K8 | E aggregate drift | A | sum of BN vs measured total: 88% (2014) → 112% (2022) | §6.4 | new buildings or double counting? |

---

## 11. Injection protocol: cleaning as a treatment (C4, RQ5)

The purpose is to obtain **known truth** for filled cells. HEEW's real filled cells have no truth, so injection is what lets us measure fill error and true inflation.

- **Source stretches:** maximal runs where $M=1$ for every member of the target group. For HEEW: Electricity and Cooling, Tier A buildings. For BDG2: electricity and chilled-water meters at sites with ≥ 10 buildings and full coverage.
- **Gap generator:** signatures are copied from HEEW's real raw gaps.
  - Gap lengths are sampled from the empirical distribution of HEEW raw-empty runs, per variable.
  - With probability $p_{\text{sim}}$, a gap is *simultaneous* across every building of a site, modelled on K1 and K2.
  - The empirical share of simultaneous gaps sets $p_{\text{sim}}$.
- **Contamination rates:** {0.5%, 2%, 8%} of cells. Masks are nested per (seed, variable, community): 0.5% ⊂ 2% ⊂ 8% (D29). The observed per-building filled share ranges from about 0.45% overall to 10.8% for the worst building (audit §5.3).
- **Hard cases:** tags on each injected gap (D29): peak (covers the building's highest hour that day), holiday (US federal holidays, §8 fallback), season edge (March–April, October–November). Fill error and gap counts per tag. Holiday rule (D33): holiday-tagged gaps are pooled over the five development seeds; a (variable, rate) pair with ≥ 200 gets no targeted placement; a pair with fewer gets targeted placement for the holiday tag only (extra building gaps covering a holiday hour, added to a copy of the main mask until each seed has 40 holiday gaps; used only for the holiday tag's fill error and counts). The pairs are decided on the development seeds and recorded in D33.
- **Cleaners compared:**

| Code | Cleaner |
|---|---|
| C0 | none (NaN kept) |
| C-lin | linear interpolation of gaps ≤ 3 h only |
| C-snaive | weekly seasonal naive fill |
| C-HEEW | authors' TCCA code, run unmodified on HEEW; I/O-only adaptation on BDG2 (every adaptation listed in `docs/transfer_protocol.md`) |
| C-BDG2 | S-H-ESD outlier removal only (BDG2's released cleaning; D23), no guard (D28), no fill |

- **Measurements:**
  - **Fill error** FE (Eq. 13), by gap length (D32):
    - **Main result A (short gaps):** C-lin vs C-snaive vs C-HEEW on their common cells, bins 1 h and 2–3 h.
    - **Main result B (all gaps):** C-snaive vs C-HEEW on their common cells, bins 1, 2–3, 4–24 and > 24 h.
    - **Result B by C-HEEW fill method (D36):** interpolated ±1 h; interpolated ±24/168/720 h; random draw; −1 = deleted. Per gap-length bin, each group's share of the injected cells and the fill error of C-snaive and C-HEEW on the group's result-B cells.
    - Each on all cells and on cells with truth > 0; PV also on daytime cells (the climatology of Eq. 7; D32, D35). Coverage per cleaner. The realised injected rate is reported next to the nominal one. C0 and C-BDG2 do not fill: VRR and removals only.
  - **Valid-reading removal rate (VRR; D31):** the share of reference cells that a cleaner deletes or replaces. Reference cells are the valid raw readings: $M=1$ or code 3, minus the cells R5 removes, minus G, B and C hours (in NB3 also minus the injected cells). Reported for every cleaner on HEEW (NB3) and BDG2 (NB6), in total and split into $M=1$ and code-3 cells. The removed cells are "valid raw readings removed", never "false" or "wrong". This tests the mechanism behind H2 on valid readings. On HEEW, C-HEEW's VRR on code-3 cells is close to circular (those are the cells its own rule replaced); the informative comparisons are C-HEEW vs C-BDG2, and both cleaners on BDG2 (NB6) (D36).
  - Then the forecasting evaluation on injected cells: I, R and τ, with LightGBM and N-HiTS (to save compute).
- **Seeds:** development seeds 100–104 for any setting choices, injecting in 2014–2017 only (D29); test seeds 0–9 run once, on 2014–2022, with the settings frozen by D36. The smallest attainable Wilcoxon p with 10 seeds is 0.002.
- **Fairness statement (playbook rule 6):** injected gaps copy HEEW's gap statistics. That favours no particular cleaner, but it is HEEW-shaped. The BDG2 transfer is the check on that.

---

## 12. Metrics

| Question | Metric | Notes |
|---|---|---|
| How much is curated? | Cell counts and energy shares by code × variable × level × year; φ (Eq. 4) | RQ1 |
| Does it inflate accuracy? | I (Eq. 8); matched ratio R (Eq. 9) with block-bootstrap CI | RQ2 / H1 |
| Version effect (training and inputs) (D53) | ΔMASE on $\mathcal{E}^{\text{meas}}$ between V0- and V1/V2-trained models; PE and MAE on $\mathcal{P}_{0.99}$ (H2a) and on $\mathcal{E}^{\text{rep}}$ (H2b; D30); MAE on $\mathcal{E}^{\text{del-cell}}$ and $\mathcal{E}^{\text{del-col}}$ (D43). $\mathcal{E}^{\text{rep}}$ and $\mathcal{E}^{\text{del-cell}}$: every training version (V0–V3) scored against raw values (D34); $\mathcal{E}^{\text{del-col}}$: coverage first (buildings and cells per evaluation year; V0 "no series, not forecastable"), then V1–V3 scored against raw values on the cells with a positive raw reading only, with the cell count (D43, D47, D48), reported apart from $\mathcal{E}^{\text{meas}}$. Decomposition (D53), for a model trained on version A and fed version B's inputs (score S(A, B), no refit), V1 (or V2) against V0: total S(V1, V1) − S(V0, V0) = training + input, with the headline (symmetric, D56) training ½[S(V1, V0) − S(V0, V0)] + ½[S(V1, V1) − S(V0, V1)] and input ½[S(V0, V1) − S(V0, V0)] + ½[S(V1, V1) − S(V1, V0)]; both one-order versions and the interaction (total − training with V0 inputs − input on the V0 model) are reported too. Deep models: test folds only, from the weights the test-fold notebook saves (D56) | RQ3 / H2 |
| Ranking stability | Kendall τ_b, top-1 agreement, number of significant reversals | RQ4 / H3 |
| Point accuracy | MASE (headline: median over series, all cells), MAE, RMSE; PV headline: daytime nMAE (daytime as in Eq. 7, D35). Secondary rows (D48): Heat and Cooling, $\mathcal{E}^{\text{all}}$, $\mathcal{E}^{\text{meas}}$ and $\mathcal{E}^{\text{rep}}$ on cells with truth > 0; PV, MASE on all cells, labelled "includes night zeros" | Never MAPE; a zero-scale series is left out and counted (D48) |
| Fill quality | FE (Eq. 13): main results A (short gaps) and B (all gaps), all cells and truth > 0, PV daytime (D32); valid-reading removal rate VRR (D31) | Injection only |
| Significance | DM-HLN with HAC per series (Holm across pairs); Wilcoxon signed-rank across series; moving-block bootstrap (weekly blocks). "Lowest" in a row (variable × level × horizon × set × version) only if the model's per-series values are lower than the next model's by a Wilcoxon signed-rank test across series, Holm-adjusted within the row family, p < 0.05; otherwise "tied"; ≤ 5 series (aggregates): ranking reported as "not tested" (D54) | Report effect sizes with CIs, not only p-values |
| Dose-response | Spearman ρ between a series' curated share and its Δτ or I | Tests H3 directly |

---

## 13. Practical impact (downstream)

1. **Peak planning:** the error in annual peak demand and in the top-10 peak hours per building and community, by data version. Peaks drive chiller sizing and demand charges.
2. **"Would the conclusion change?":** recreate the typical setup of a published HEEW or ASU forecasting paper (region or community level, one year held out). Report whether its headline model comparison survives under $\mathcal{E}^{\text{meas}}$. Name no paper as wrong; describe it as a sensitivity check of a common setup.
3. **Coverage warning:** how much "region" PV, heat and cooling actually represent the campus (§6.4 of the audit). This is a short paragraph, not an experiment.

---

## 14. HEEW-R release

- **Files:** for each series, a parquet file with `value`, `code` (0–6, NI, M̄), `Z`, `S_ours` and `completeness`. Also `weather.parquet` with flags.
- **Scripts:** the scripts that rebuild every file from the figshare archive (verified by hash).
- **Docs:** a data dictionary.
- **Licence:** CC BY 4.0 for derived data, if HEEW's licence allows it (**check in P3**); MIT for code.
- **Not redistributed:** the raw HEEW files. We point to figshare and use the hash.

---

## 15. Baselines, ablations, generalisation

- **Baselines:** seasonal naive (the floor), Ridge on Tao's vanilla benchmark terms (classical; MSTL + AutoETS dropped, D42), LightGBM (the sub-field's standard). The deep models are N-HiTS (h = 1 and day-ahead) and PatchTST (day-ahead only), Tier A; their aggregates reuse the building-level configuration and every fit stops at 1,000 steps (D49).
- **Ablations and controls:**
  - (a) Training-only vs evaluation-only contamination (the factorial cells in §7).
  - (b) Input-only contamination.
  - (c) V2 vs V1: does our minimal cleaning help or hurt on $\mathcal{E}^{\text{meas}}$?
  - (d) V3 removal-style vs V0 fill-style.
  - (e) Exclude the K-episodes, to show the results are not driven by one event.
  - (f) Chronos zero-shot, with no training contamination.
  - (g) BN139 sensitivity (D41, pre-stated): NB5 reports $\mathcal{E}^{\text{all}}$, $\mathcal{E}^{\text{meas}}$ and $\mathcal{E}^{\text{rep}}$ (Electricity, building level) with and without BN139, whose 5,151 code-3 readings have an undetermined status (F33).
- **Generalisation:**
  - BDG2 injection and cleaning transfer (§11).
  - If time allows, a third, small dataset with raw data only, used for the injection test.

---

## 16. Figures and tables plan

| ID | Content | Source |
|---|---|---|
| Fig 1 | Provenance heatmap: buildings × time, coloured by code family | NB1 |
| Fig 2 | Curated share by variable × level × year | NB1 |
| Fig 3 | Episode panels K1, K3, K4: raw vs published | NB1 |
| Fig 4 | Inflation I and ratio R by model × horizon × variable | NB5 |
| Fig 5 | Ranking bump chart: V0 / $\mathcal{E}^{\text{all}}$ → V1 / $\mathcal{E}^{\text{meas}}$ | NB5 |
| Fig 6 | Peak bias PE by training version | NB5 |
| Fig 7 | Injection: FE vs gap length per cleaner; VRR per cleaner | NB3 |
| Fig 8 | Transfer to BDG2: I, R, τ per cleaner | NB6 |
| Fig 9 | Protocol diagram (the basis for the graphical abstract) | NB7 |
| Tab 1 | Data inventory + hash | P0 |
| Tab 2 | Provenance typology with counts | NB1 |
| Tab 3 | Data versions and cleaners | guide §7, §11 |
| Tab 4 | Models, hyperparameter spaces, budgets | NB4 |
| Tab 5 | Main factorial results (MASE) | NB5 |
| Tab 6 | τ, reversals, DM summary | NB5 |
| Tab 7 | Transfer results | NB6 |
| Tab 8 | Reporting checklist (C5) | NB7 |

---

## 17. Roadmap

| Phase | Work | Gate |
|---|---|---|
| P3 | Repo setup, `CLAUDE.md`, logs seeded with D01–D08 and F01–F10 (below); port the audit scripts to `src/audit/` | Audit numbers reproduced from the code (hash match, §5.1 counts identical) |
| P4 / NB1 | Provenance mask (exact), flags Z/A/W, episode catalogue and figures | Tab 2 + Fig 1–3; counts equal the audit |
| NB2 | Build V0–V3 + HEEW-R; data dictionary | Each version rebuilt from the hash; unit tests on R1–R8 |
| NB3 | Injection benchmark on HEEW (dev seeds → freeze → test seeds once) | FE, VRR, I/R with known truth; "test seeds spent" logged |
| NB4 | Forecasting benchmark: dev fold tuning → freeze → test folds A and B once (D58) | All Tier A/B runs complete; scores per fold and per test year; "test folds spent" logged |
| NB5 | Analysis: I, R, PE, τ, DM, dose-response; downstream §13 | `results_summary.md` §RQ2–RQ4 filled |
| NB6 | BDG2 transfer (same frozen design) | Tab 7; `transfer_protocol.md` complete |
| NB7 | Final figures/tables, MANIFEST, HEEW-R release, checklist | Every number traceable to a file |
| P9 | Paper (handoff doc → outline → sections in the playbook's order) | Each section passes the §10 checklist |
| P10 | Robustness, journal check, submission | Submission checklist complete |

---

## 18. Risks and threats to validity

| Risk | Mitigation |
|---|---|
| Effects are small at region level | Pre-stated in §2. Report by level; H3's dose-response makes a small aggregate effect informative. |
| Measured cells are not missing at random (gaps cluster in outages) | Matched ratio (Eq. 9); a sensitivity check scoring only measured cells > 48 h from any gap vs near gaps; discussed as a limitation |
| "Just a data-cleaning paper" objection | The factorial design, injection with known truth, transfer to a second dataset, and a protocol. The contribution is evaluation methodology, not a dataset fix. |
| Tone toward the HEEW authors | Neutral wording; report what the code does, not intent; consider contacting the authors before submission; credit them for releasing raw data and code, which made the study possible |
| The authors' code on BDG2 needs adaptation | I/O-only changes, listed one by one; also run C-HEEW as a re-implementation from Eq. 5 and show both agree on HEEW |
| Observed weather used as the forecast | Applied equally to all models; stated as a limitation |
| Tuning leakage | One dev fold; test folds and test seeds run once; recorded as D08 |
| Compute | Tier B limits deep models; PatchTST day-ahead only (D49); Colab runs with a resumable loop over (fold, model, version, seed) |
| Deep models' aggregates reuse the building-level configuration, while LightGBM and Ridge search their aggregates (D44, D49) | Stated as a limitation wherever models are compared at aggregate level |
| Deep models stop at a fixed 1,000-step budget (D49) | The same budget in every version; best step and last-100-step slope recorded per fit; results labelled "budget-capped" |
| Licences | Check HEEW and BDG2 licences in P3; never redistribute raw files without permission |
| Other papers used ASU data from a different download | Their results are not re-judged. §13 uses a generic setup only. |

---

## 19. References

**Verify every entry from its DOI record (Crossref) before citing (playbook rule 7). Status: unverified unless marked.**

- Dong H. et al. (2025) A hierarchical dataset on multiple energy consumption and PV generation with emissions and weather information. *Scientific Data* 12:1727. doi:10.1038/s41597-025-06010-8. Read for the audit.
- Dong H., Zhu J., Chung C.Y. (2025) HEEW dataset, figshare. doi:10.6084/m9.figshare.28425647.
- Miller C. et al. (2020) The Building Data Genome Project 2. *Scientific Data* 7:368. doi:10.1038/s41597-020-00712-x.
- Hussain A. et al. (2025) Analyzing the effect of error estimation on random missing data patterns in mid-term electrical forecasting. *Electronics* 14(7):1383.
- Lee K. et al. (2024) Evaluating missing data handling methods for developing building energy benchmarking models. *Energy* 308.
- Fu C., Quintana M., Nagy Z., Miller C. (2024) Filling time-series gaps using image techniques… building energy data imputation. arXiv:2307.05926 (check the journal version).
- Leprince J. et al. (2023) Hierarchical learning, forecasting coherent spatio-temporal individual and aggregated building loads. *Applied Energy* 348.
- Hewamalage H., Ackermann K., Bergmeir C. (2023) Forecast evaluation for data scientists: common pitfalls and best practices. *Data Mining and Knowledge Discovery* 37.
- Diebold F.X., Mariano R.S. (1995) Comparing predictive accuracy. *J. Business & Economic Statistics* 13(3).
- Harvey D., Leybourne S., Newbold P. (1997) Testing the equality of prediction mean squared errors. *Int. J. Forecasting* 13(2).
- Hyndman R.J., Koehler A.B. (2006) Another look at measures of forecast accuracy. *Int. J. Forecasting* 22(4).
- Ke G. et al. (2017) LightGBM. *NeurIPS*.
- Challu C. et al. (2023) N-HiTS. *AAAI*.
- Nie Y. et al. (2023) PatchTST: A time series is worth 64 words. *ICLR*.
- Ansari A.F. et al. (2024) Chronos: learning the language of time series. *TMLR* (check the Bolt variant).
- Hochenbaum J., Vallis O., Kejariwal A. (2017) Automatic anomaly detection in the cloud via statistical learning (S-H-ESD). arXiv:1704.07706.
- **Search in P9:** literature on benchmark validity and data provenance in ML, and recent papers using ASU Campus Metabolism data, to position against.

**Target journals** (check the current cost model, playbook P10):
- **Applied Energy:** first choice; hybrid journal.
- **Energy and Buildings:** hybrid.
- **Applied Soft Computing:** hybrid.
- **Energy and AI:** fully open access, so an APC applies. Only if the APC is acceptable.

---

## Seed entries for the logs (P3)

**Decisions:**
- **D01:** Topic: Idea 1 (curation and benchmarks). Rejected: Idea 2 (hierarchical forecasting under COVID) and Idea 3 (carbon-aware cooling), both kept for follow-ups.
- **D02:** Build from the raw files; the published files are used only as V0.
- **D03:** The provenance mask comes from the exact raw/published diff, not from pattern-based guessing (audit §5.7).
- **D04:** Emission and Total Energy are excluded as targets (deterministic functions of the others).
- **D05:** Tier A/B scope as in §8.
- **D06:** Missing inputs for deep models are filled for inputs only, with a mask channel; targets are never filled.
- **D07:** Dev fold 2017; test folds 2018–2022 with an expanding window. Test folds superseded by D58: A (train 2014–2017, test 2018–2019) and B (train 2014–2019, test 2020–2022).
- **D08:** Test folds and test seeds are run once. *To be written when spent.*

**Findings** (from the audit; confidence: solid):
- **F01:** The authors' code reproduces the published files exactly.
- **F02:** CRAC is not applied.
- **F03:** 205,125 filled cells.
- **F04:** 129,018 replaced readings.
- **F05:** 294,712 positive heat and cooling readings deleted to −1.
- **F06:** Zero runs of ≥ 24 h in 102 buildings.
- **F07:** Aggregates are sums of buildings, not measured totals.
- **F08:** Emission is deterministic.
- **F09:** Weather is from KPHX via Weather Underground; the pressure is station pressure.
- **F10:** Pattern-based detection of filled cells is unreliable (precision 0.08–0.53).
