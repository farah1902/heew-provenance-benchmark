# Methods (as implemented)

This file describes the method exactly as the code implements it, in paper-ready form. It is filled from P4 (NB1)
onwards. The equations are those of `docs/research_guide.md` §6, as corrected by `docs/decisions.md`.

## Data access (`src/heew_io.py`)

**Source.** `HEEW-20250912.zip` (SHA-256 `6e206eec…2726`) is extracted to `data/raw/HEEW-20250912/` by
`tools/get_data.py`.

**Reading.** Every CSV is read with pandas' default reader, as in the authors' code. Each file must have 78,888
rows whose Year/Month/Day/Hour columns equal the hourly grid 2014-01-01 00:00 … 2022-12-31 23:00. A column holding
a non-numeric string is coerced to numeric, and the number of coerced cells is logged in the cache metadata.

**Array layout.** Energy arrays have shape (152, 78,888), with rows Total, CN01–CN04, BN001–BN147. Communities:

| Community | Buildings |
|---|---|
| CN01 | BN001–011 |
| CN02 | BN012–036 |
| CN03 | BN037–136 |
| CN04 | BN137–147 |

## Provenance codes 0–6 (`src/provenance.py::mask_codes`)

The codes come from the raw value r and the published value p of each building cell:

| Code | Name | Raw value r | Published value p |
|---|---|---|---|
| 0 | unchanged | valid (r > −0.01) | \|p − r\| ≤ 10⁻⁶ |
| 1 | filled from empty | empty | ≠ −1 |
| 2 | filled from code | r ≤ −0.01 | ≠ −1 |
| 3 | replaced | valid | ≠ r and ≠ −1 |
| 4 | deleted | valid | −1 |
| 5 | placeholder over empty | empty | −1 |
| 6 | placeholder over code | r ≤ −0.01 | −1 |

**Families.** M = {0}, S = {1, 2, 3}, D = {4}, P = {5, 6}.

**Check.** The codes are identical to the P0 audit mask in every cell (NB1 §1).

## Flags

- **Z (guide Eq. 3).** A run of exactly 0 lasting at least 24 h that lies strictly between the first and the last
  positive value of the published series. Computed on all 152 series. It counts as a flag only for Cooling and
  Heat. Measured truth is M = 1[m = 0] · (1 − Z) (Eq. 2).
- **A (guide Eq. 4).** For an aggregate with members C:

  φ_t = Σ_{s∈C} |p_{s,t}| · 1[m_{s,t} ∈ {1,2,3}] / Σ_{s∈C} |p_{s,t}|

  with p = −1 counted as 0. It is computed for Total and CN01–CN04, for every hour, and pooled by year as energy
  shares. The yearly *deleted share* is D / (Σ |p| + D), where D is the sum of the raw values r > 0 of the members'
  code-4 cells.
- **W.** `filled` = the raw weather cell is empty and the published cell is present. `impossible` = Temperature,
  Dew Point and Humidity are all exactly 0 in the same hour, or Pressure is exactly 0.

## HEEW cleaning re-implemented (`src/tcca.py`, D14)

The function applies these steps to one raw building column, in this order (from `energy_data_cleaning.py`,
commit 3d8575f):

1. Values ≤ −0.01 become NaN.
2. If every value is NaN, the column becomes −1 everywhere and the remaining steps are skipped.
3. Otherwise, a leading run of NaN becomes −1.
4. The threshold is θ = 5 · Q75, with Q75 the numpy linear-interpolation percentile over the non-NaN cells (the −1
   cells of step 3 included). Values > θ become NaN ("outliers").
5. NaN cells are filled one by one in time order, so a filled value can serve later fills. For k = 1, 24, 168, 720 h
   in turn, the first pair (t − k, t + k) with both values present and inside the series gives the mean of the
   pair, rounded to 3 decimals (`np.round`).
6. If no such pair exists, one value is drawn from the column's current non-NaN cells with pandas
   `Series.sample(1, random_state=77)`. The −1 cells are part of this pool. The position drawn depends only on the
   number of non-NaN cells.
7. A column whose values are all close to 0 (`np.isclose`) becomes −1 everywhere.
8. The aggregation script rounds every value to 3 decimals (`published_value`).

**Cell labels.** Each cell is labelled with the step that produced it:

| Label | Meaning |
|---|---|
| 0 | kept |
| 1–4 | filled from the ±1 / ±24 / ±168 / ±720 h pair |
| 5 | random draw |
| 6 | leading run set to −1 |
| 7 | all-empty column set to −1 |
| 8 | all-zero column set to −1 |

**Check.** The output equals every published building value (F12).

## Episode catalogue (NB1 §10, D13)

| Episode | Definition |
|---|---|
| K1 | The run of hours with region Electricity φ > 0.5 that contains the longest run of hours where every building is raw-empty |
| K2 | Every other hour with region Electricity φ > 0.5 |
| K3 | BN144 PV code-3 cells |
| K4 | BN106, BN037 and BN082 Cooling |
| K5 | The longest Z run of BN110–BN113 Electricity |
| K6 | −1 cells inside the span of each Electricity column that is not −1 |
| K7 | Impossible weather hours |
| K8 | Sum of raw building Electricity / raw region total, pooled by year, over hours with a valid total (0 < r < 10⁷) |

The check made for each episode is listed in `results/nb1_provenance/episodes.csv`.

## Figures (NB1)

- **Fig 1.** Each cell is a building-day, coloured by the most severe family among its 24 hours: D > S > Q
  (zero run on a code-0 cell) > M > P.
- **Fig 2.** Yearly synthetic and deleted shares (above) on one log axis; years with a share of 0 are not drawn.
- **Fig 3.** Raw vs published values for K1 (region sum), K3 (the week with the most replaced cells) and K4
  (daily mean from 2014 until six months after the last positive reading).

## Flags G, B, C and EX (NB2 §1, §4, §5; D15, D17, D19, D20)

- **Valid raw sum.** S_t = sum over the 147 buildings of the raw Electricity readings with −0.01 < r < 10⁷ (Eq. 1).
- **Active building** (D15): hour t lies between the building's first and last valid raw Electricity reading.
- **G** (Eq. 3b): at least 50 % of the active buildings are raw-missing (empty or ≤ −0.01) in Electricity.
- **B** (Eq. 3b): within ±1 h of a G hour and not itself G.
- **C** (Eq. 3c): S_t < 0.5 · S_{t−168} and S_t < 0.5 · max(S_{t−1}, S_{t+1}), and not B and not G (D19).
- G, B and C apply to every building cell (all four metered variables) and every aggregate at that hour.
- **EX** (D20): a building whose published column is entirely −1 although its raw column has valid readings. EX
  members are left out of every aggregate sum and membership check in V1–V3; their cells keep their own status.
- **Truth** (Eq. 2, D19): M = 1[m = 0] · (1 − Z) · (1 − G) · (1 − B) · (1 − C). Z counts for Electricity and PV; for
  Cooling and Heat it is a flag only (D18). Aggregate truth Magg (D20): every non-EX member M = 1 or not installed,
  not all non-EX members not installed, and not a G, B or C hour.

## Data versions V0–V3 (NB2 §5; guide §7; D18–D22)

Built by `src/versions.py::build_all` from the archive files only. Cell status: present, missing, not installed (NI),
filled by us (S). NI = the leading run before a building's first valid raw reading, or the whole column (R2).

| Version | Buildings | Aggregates (Total, CN01–CN04) |
|---|---|---|
| V0 | published values, unchanged | published, unchanged |
| V1 | raw; NaN where v = 0, code 4, or Z (Electricity, PV) | sum of the non-EX members when every non-EX member is present or NI; else missing; missing at B and C hours |
| V2 | raw with R1 (empty, ≤ −0.01 → missing), R3 (−0.01 < r < 0 → missing), R5 (≥ 10⁷ or > 10 × p99.9 of the positive valid readings → missing), code 4 → missing, R6 (runs ≤ 3 h with values on both sides → linear interpolation, S); Z, B, C cells keep their value | R7 over the non-EX members: sum of members with a value; completeness = Σ w (measured members) / Σ w (installed members), w = mean valid raw reading of the member; missing at B and C hours |
| V3 | V1 plus the C-BDG2 removals (below) → NaN | as V1 |

**C-BDG2 (V3, D22; `src/cbdg2.py`).** BDG2's cleaning as coded in its notebooks 05 and 10 (Zenodo v1.0), run on
the valid raw values of each building column (Eq. 1; other cells NaN):
1. Electricity: every exact 0 → removed.
2. PV, Cooling, Heat (BDG2's other meters): runs of exact 0 ended by the next non-zero row (a NaN ends a run too);
   cnt = run length − 1; runs with cnt > 24 are removed whole; a run that reaches the last row keeps its last zero.
3. S-H-ESD as R `AnomalyDetection::ad_ts(max_anoms = 0.02, direction = 'both')` on the non-NaN values in time order,
   detected on the raw values: period from the gap between the last two timestamps (≥ 1 day → 7, ≥ 1 h → 24);
   max_anoms raised to 1/n if smaller; R's errors (n ≤ 2 periods; trunc(n · max_anoms) = 0) give no anomaly; STL
   with a periodic seasonal, robust (1 inner, 15 outer iterations), trend window 37 h with jump 4; residual =
   x − seasonal − median(x); generalized ESD with median and MAD (× 1.4826; stop when MAD = 0), two-sided,
   alpha = 0.05, at most trunc(n · max_anoms) anomalies; among equal largest deviations the earliest time is taken.
   One pass over the whole series (longterm = FALSE). Every raw value equal to 9999 is also removed (BDG2's
   `removeAnoms` marks outliers with 9999 and then removes every 9999 in the file).
The periodic STL seasonal is computed in closed form (the robustness-weighted mean of each phase minus the mean over
the period; equal to statsmodels' STL to about 1e-5). Removed values become NaN; nothing is filled.

**C-BDG2 check against BDG2's release (D22 gate; `tools/check_cbdg2.py`, `tools/diagnose_cbdg2.py`).** For each of
BDG2's 8 meters, the raw file is cleaned three ways (zero rules only, outlier step only, both) and compared cell by
cell with the released `<meter>_cleaned.csv`. A cell agrees when both are NaN or both hold the same value
(|diff| ≤ 1e-9 · max(1, |value|)). Differing columns get one cause: the release removed nothing; MAD at rounding
level (< 1e-6 × the series' standard deviation); or edge of the detection (other).

**V1 fold rule (D20; `src/versions.py::v1_aggregate_folds`).** For each aggregate and fold (dev: 2014–2016; test
year Y: 2014 to Y − 1), present share = hours with V1 status *present* / all hours of the training years; the
aggregate enters the V1 training arm of that fold only if the share is ≥ 0.5.

**Weather.** V0 published; V1 and V3 raw; V2 rule R8: T, Td and RH all 0 → those three missing; pressure 0 →
missing; gaps ≤ 3 h interpolated (S); `Pressure` renamed `StationPressure`.

**Reproducibility.** Every array's SHA-256 (dtype, shape and bytes) is stored in
`results/nb2_versions/versions_manifest.json`. `tools/rebuild_versions.py` checks the archive SHA-256 and the CRC-32 of
each extracted CSV against the archive, parses the CSV files again, rebuilds and compares every hash.
