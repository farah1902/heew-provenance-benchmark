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
