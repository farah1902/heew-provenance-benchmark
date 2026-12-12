# Findings

One entry per empirical result, numbered F01, F02, … Numbers are never reused or renumbered. Confidence:
*solid* (exact, reproduced from code), *strong* (robust but with a stated limit), *provisional* (needs more evidence).

Template:
```markdown
### F<n> — <the finding as a sentence> — *solid | strong | provisional*
- **Evidence:** <numbers with the exact source file>.
- **Reading:** <what it means, and its limits>.
- **Paper:** <section, table or figure where it is used>.
```

F01–F10 come from the P0 audit (`docs/HEEW_audit.md`, generated 2026-12-01 from archive SHA-256
`6e206eec75566888b80e29cb254fd3214ac16b8675099c2f493a2dcab9032726`). Their numbers are re-checked from the ported code
in `results/audit/` (see the research log, 2026-12-04).

---

### F01 — The authors' code reproduces the published files exactly — *solid*
- **Evidence:** the four cleaning/aggregation scripts of github.com/hanjiang98/HEEW-dataset (commit 3d8575f), run
  unmodified on the released raw files, give 0 differing cells in all 152 energy files × 6 columns and in the weather
  file. Two set-up deviations were needed (separate raw folders for energy and weather; a stand-in folder for the
  CRAC output, never read). Audit §5.8.
- **Reading:** the published files are fully determined by the raw files and the code, so the raw/published diff is an
  exact provenance record (D03).
- **Paper:** §3 Data (provenance), data availability statement.

### F02 — The CRAC stage (k-means + ratio correction) described in the paper is not applied — *solid*
- **Evidence:** 0 lines in the repository implement KMeans, k = 3, epsilon = 3000 or the ratio correction; the only
  read of the CRAC output folder in `energy_data_aggregation.py` sits under a condition a 0-based index never meets;
  the published files are reproduced exactly without it (F01). Audit §1.4 (paper vs code), §5.8.
- **Reading:** the published files are TCCA output plus aggregation. Describe them that way (guide §4).
- **Paper:** §3 Data; corrections table.

### F03 — 205,125 building cells in the published files are filled in — *solid*
- **Evidence:** categories 1+2+3 of the exact mask over 147 buildings: Electricity 49,932; PV 16,228; Cooling 81,068;
  Heat 57,897. Audit §5.1; `results/audit/imputation_mask.npz`.
- **Reading:** "0% missing" in the published files means "filled", not "measured".
- **Paper:** RQ1; Tab 2; Fig 1–2.

### F04 — 129,018 raw readings above 5×Q75 were replaced by filled-in values — *solid*
- **Evidence:** category 3 (replaced value): Electricity 15,098; PV 15,143; Cooling 44,087; Heat 54,690. BN144 PV:
  14,135 of 78,888 hours replaced. Audit §5.1, §10.
- **Reading:** the outlier rule acts on the upper tail, so it can remove real peaks (tested by H2).
- **Paper:** RQ3 / H2 motivation; episode K3.

### F05 — 294,712 positive heat and cooling readings were deleted to the "not installed" placeholder −1 — *solid*
- **Evidence:** Cooling 142,974 positive readings in 17 buildings; Heat 151,738 in 25 buildings; 44 columns in all,
  37 of them with a raw upper quartile of 0 (threshold 5×Q75 = 0). Example: BN106 Cooling, 10,012 positive raw hours
  up to 525.6 Ton, all −1 when published. Audit §5.2.
- **Reading:** cooling and heat availability in the published files (89 and 45 buildings) is lower than in the raw
  data; the paper's availability shares do not match (audit claim 7).
- **Paper:** RQ1; evaluation set E^del; episode K4.

### F06 — Electricity has zero runs of ≥ 24 h inside active periods in 102 buildings — *solid*
- **Evidence:** 583 runs, 284,760 hours. BN110–BN113 read 0 for the same 23,289 hours (2019-08-01 04:00 to
  2022-03-28 12:00); in the raw files 93,088 of those 93,156 cells are 0 and 68 are empty. Audit §3.4, §10.
- **Reading:** the zeros are in the source, not created by the cleaning; they are flagged Z and excluded as targets
  (guide Eq. 3, R4).
- **Paper:** §3 Data quirks; episode K5.

### F07 — Community and region files are sums of the buildings, not the source's measured totals — *solid*
- **Evidence:** cleaned aggregates equal the member sums with −1 as 0 (max |difference| 5.1e-11). Against the measured
  totals in the raw files, the 147 buildings make up 37.9% of region PV, 88.7% of region cooling, 82.3% of region heat
  and 99.7% of region electricity (pooled); the electricity share moves from 87.7% (2014) to 112.1% (2022); CN01
  cooling 163.9%. Audit §6.1, §6.4.
- **Reading:** the hierarchy is exact by construction but describes metered buildings, not the whole campus.
- **Paper:** §3 Data; downstream §13 (coverage warning); episode K8.

### F08 — Emission (and Total Energy) are deterministic functions of the metered columns — *solid*
- **Evidence:** Emission = (TotalEnergy × 1000/3.41 − max(PV, 0)) / 1000 × 0.542761 fits 147 of 147 buildings within
  0.001 t (max 0.0006); the shared-PV formula described in the paper fits 3 of 147. Total Energy follows
  E × 3.41/1000 + C × 3.41/0.284/1000 + H (147 of 147 within 0.001 mmBTU). Audit §7.1–7.2.
- **Reading:** both columns add no information as targets (D04).
- **Paper:** §3 Data; scope.

### F09 — Weather comes from station KPHX via Weather Underground, and "pressure" is station pressure — *solid*
- **Evidence:** the scraper URL is fixed to KPHX for all four city names; pressure median 28.70 inHg, 97.1% of hours
  below 29 inHg; no solar radiation column; 15 hours at T = 0 °F. Audit §8.
- **Reading:** one station for the whole region; rename the column `StationPressure`; irradiance must come from an
  external source if needed.
- **Paper:** §3 Data; HEEW-R rule R8.

### F10 — Pattern-based detection of filled cells is unreliable — *solid*
- **Evidence:** against the exact mask, the fingerprint heuristics reach precision 0.08–0.53 and recall 0.42–0.56
  (after excluding constant triples). Audit §5.7.
- **Reading:** without raw data and code, the curated cells of a benchmark cannot be located well; this motivates C1.
- **Paper:** §2 Problem; §3 Data.

### F11 — The P0 audit is reproduced from this repository — *solid*
- **Evidence:** `results/audit/repro_check.json`: archive SHA-256 and size equal the audit header
  (`6e206eec…2726`, 244,469,660 bytes); the §5.1 table is identical in all 36 cells and equal to `sec5.json`. In
  addition, `results/audit/imputation_mask.npz` equals the P0 mask in every cell (4 variables × 147 × 78,888;
  0 differing) and `imputation_mask_summary.csv` is identical. The full report rebuilt from the repository
  (`results/audit/HEEW_audit.md`, including the 27-min re-run of the authors' code) has 82 of 82 tables; 79 are
  identical and 3 differ only in run times (2 tables) and in the line counts of 4 ported scripts. Over the whole text
  (1,822 lines each, ported paths mapped back), 8 lines differ, all of them run times, the run instruction or
  script line counts. The re-run again gives 0 differing cells against the published files (§5.8).
- **Reading:** the P3 gate (guide §17) is met; F01–F10 rest on code in this repository.
- **Paper:** data availability; reproducibility statement.

### F12 — The cleaning re-implementation reproduces every published building value — *solid*
- **Evidence:** `src/tcca.py` on the raw files, followed by the final rounding, gives 0 cells that differ from the
  published files. This holds for Electricity, PV, Cooling and Heat (147 buildings × 78,888 h each).
  `results/nb1_provenance/summary.json` checks `tcca_reproduces_published_*`.
- **Reading:**
  - Every published building cell can be traced to the cleaning step that produced it
    (`results/nb1_provenance/fill_labels.npz`).
  - The same cleaner can be applied to injected gaps (guide §11).
- **Paper:** §3 Data (provenance); §4 Method (C-HEEW cleaner).

### F13 — About 4 in 10 filled cells are random draws, not interpolations — *solid*
- **Evidence:** a filled cell (codes 1–3) is a random draw when no ±1/24/168/720 h pair exists. The value is then
  drawn from the same column with seed 77. Shares of filled cells drawn this way:
  - Electricity: 23,915 of 49,932 (47.9 %)
  - PV: 5,983 of 16,228 (36.9 %)
  - Cooling: 30,001 of 81,068 (37.0 %)
  - Heat: 21,069 of 57,897 (36.4 %)

  Example: BN144 PV, 5,913 of its 14,135 replaced readings. Source: `results/nb1_provenance/tcca_mechanisms.csv`
  and `fill_methods.csv`.
- **Reading:**
  - A random draw takes a value from another time of the series. Its hour, season and level are unrelated to the
    gap.
  - These cells are a separate, probably harder case for forecast scoring (H1). Keep the label as a stratum.
- **Paper:** §3 Data; §5 Results (stratify R by fill method).

### F14 — Readings are deleted to −1 by two mechanisms: θ = 0 columns and random draws of −1 — *solid*
- **Evidence (`results/nb1_provenance/tcca_mechanisms.csv`, `deleted_columns.csv`):**
  - **θ = 0 columns.** When a column's Q75 is 0, θ = 5 · Q75 = 0 and every positive reading is treated as an
    outlier. The refilled column is all close to 0, so the zero-column rule sets it to −1.
    - Cooling: 137,341 of 142,974 deleted positive readings, in 11 of 17 columns. These include BN106 (10,012 h,
      max 525.6 Ton), BN037 (10,344 h, max 1,307.4 Ton) and BN082 (10,344 h, max 155.1 Ton).
    - Heat: all 151,738 deleted positive readings, in 20 of 20 columns.
  - **Random draws of −1.** The random fallback samples from all non-NaN cells, including the −1 cells of the
    leading run, so it can write −1 inside the active period. This affects:
    - 5,633 deleted positive Cooling readings (e.g. BN123, BN142, BN018);
    - the 31 deleted Electricity readings;
    - all 777 interior −1 cells in Electricity (BN018, BN048, BN053, BN142; BN053 has 744 of them).
- **Reading:**
  - The deletions are side effects of the outlier threshold and the fallback. They are not an explicit choice per
    building.
  - Audit §5.2 counts are reproduced exactly (gate check `deleted_equal_audit_5_2`).
- **Paper:** §3 Data; typology (code 4).

### F15 — K1 is 15 h of fully synthetic region electricity, of which 14 h have no building reading at all — *solid* (numbers); *provisional* (reading)
- **Evidence (`results/nb1_provenance/episodes.csv`):**
  - Region Electricity φ = 100 % from 2021-05-18 19:00 to 05-19 09:00 (15 h). All 147 buildings are raw-empty in
    14 of those hours.
  - **09:00:** 126 buildings empty, 2 coded, and 19 readings of exactly 0, kept as measured (code 0).
  - **18:00 (the hour before):** 5 buildings empty, 4 coded. The valid raw readings sum to 5,353 kW, against
    22,178 kW at 17:00, and are kept as measured.
  - **Fill offsets used in K1:** ±1 h 146 cells, ±24 h 2,012, random draw 13.
  - **K2 (other hours with φ > 0.5):** 2016-03-23 16:00, 2016-05-23 02:00 and 2021-04-21 08:00–09:00.
- **Reading:**
  - This corrects guide §5/§10, which says "all 147 BN empty for 15 h".
  - The hours around a campus-wide gap carry readings that the exact mask calls measured but that look partial
    (a 76 % drop in the valid sum at 18:00, and zeros at 09:00). Codes 0–6, Z and W do not flag them.
  - NB2 should consider a rule for such boundary hours (author's decision).
- **Paper:** §3 Data; episode table.

### F16 — K4: the CN03 total neither confirms nor rules out that the deleted cooling loads are real — *provisional*
- **Evidence:** the comparison covers the hours when deleted CN03 Cooling readings are positive and the raw CN03
  total is valid (22,028 h, 2014-01-01 to 2020-10-18).
  - The published members sum to 78.1 % of the raw CN03 total.
  - With the deleted readings added back, they sum to 80.4 %.
  - The Pearson r between (CN03 total − published members) and the deleted readings is 0.21.

  Source: `results/nb1_provenance/summary.json` → `k4_check`.
- **Reading:**
  - Adding the deleted readings back moves the member sum towards the total, but the link is weak.
  - The raw community totals themselves are not member sums (F07, K8), so this check cannot decide the question.
  - Keep K4 cells as *deleted*, not *wrong*.
- **Paper:** §3 Data (K4), with this caveat.

### F17 — The zero run of K5 and the impossible weather hours of K7 are already in the raw files — *solid*
- **Evidence (`results/nb1_provenance/episodes.csv`):**
  - **K5:** BN110–BN113 Electricity, 2019-08-01 04:00 to 2022-03-28 12:00 (23,289 h). Of the 93,156 raw cells,
    93,088 are exactly 0 and 68 are empty.
  - **K5 check:** in the 30 days before the run, the four buildings averaged 30 kW in total. Across the start of
    the run, the raw CN03 total went from 25,089 to 26,867 kW (+1,779), and the other CN03 members from 25,288 to
    27,404 kW (+2,116).
  - **K7:** there are 17 impossible weather hours: 15 with T = Td = RH = 0 and 3 with pressure = 0. All 17 are
    present in the raw weather file.
- **Reading:**
  - The cleaning did not create these anomalies. It kept them, and they appear as measured cells.
  - The CN03 total cannot resolve a 30 kW change, so "meter swap or outage?" (K5) stays open.
- **Paper:** §3 Data (Q family).

### F18 — K8: the sum of raw building electricity drifts from 88 % to 112 % of the raw region total — *provisional*
- **Evidence:** pooled over hours with a valid raw region total, the sum of raw building Electricity as a share of
  that total, by year (number of buildings with any positive reading in brackets):

  | Year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 |
  |---|---|---|---|---|---|---|---|---|---|
  | Share | 87.7 % | 96.6 % | 97.0 % | 97.8 % | 100.4 % | 100.7 % | 103.1 % | 104.7 % | 112.1 % |
  | Buildings | 135 | 138 | 138 | 143 | 145 | 146 | 142 | 142 | 146 |

  Source: `results/nb1_provenance/episodes.csv`.
- **Reading:**
  - The number of metered buildings explains the early rise. It does not explain the shares above 100 % from 2018,
    when the count is flat or falls.
  - Double counting or a change in what the region meter covers would fit. Neither is shown.
- **Paper:** §3 Data (A family, K8).

### F19 — 19 campus-wide gap hours in 4 episodes give 8 boundary hours B — *solid*
- **Evidence:** Eq. 3b (D15) gives G = 19 h and B = 8 h, with 2 B hours per episode. Source:
  `results/nb2_versions/gap_episodes.csv`, `summary_part1.json`.

  | Episode | Start | End | Hours | Missing of active | B hours |
  |---|---|---|---|---|---|
  | G1 | 2016-03-23 16:00 | 2016-03-23 16:00 | 1 | 137 of 138 | 15:00, 17:00 |
  | G2 | 2016-05-23 02:00 | 2016-05-23 02:00 | 1 | 77 of 138 | 01:00, 03:00 |
  | G3 | 2021-04-21 08:00 | 2021-04-21 09:00 | 2 | 146 of 146 | 07:00, 10:00 |
  | G4 = K1 | 2021-05-18 19:00 | 2021-05-19 09:00 | 15 | 127–146 of 146 | 05-18 18:00, 05-19 10:00 |

  - The 19 G hours are exactly the audit's 19 hours with region Electricity φ > 50 % (gate check).
  - The counts are the same (19 / 8) with two other definitions of *active*: published value not a placeholder,
    and all 147 buildings.
- **Reading:** B removes 8 h × all building cells from the truth set. Flag B affects very little data, and the
  result does not depend on the choice of *active*.
- **Paper:** §3 Data; truth set (Eq. 2).

### F20 — Drop check: 32 hours with a > 50 % drop in the valid raw electricity sum outside the gaps; 2 are B hours — *solid* (counts); *provisional* (reading)
- **Evidence (`results/nb2_versions/drop_check.csv`):**
  - 32 hours on 24 days meet the condition: the valid raw building Electricity sum is > 50 % below the same hour
    one week earlier, while fewer than 50 % of the active buildings are missing.
  - 2 of them are B hours: 2021-04-21 10:00 and 2021-05-18 18:00.
  - The largest drops are 2017-04-09 12:00 (−93.6 %, 1 building missing), 2021-04-21 10:00 (−91.4 %, B) and
    2022-02-09 06:00 (−88.7 %, 0 missing).
  - In several of the 10 largest drops, the hours before and after are at normal level. One example is
    2017-12-22 20:00: 22,079 → 5,426 → 21,360 kW, with 0 buildings missing.
  - The published Total keeps these dips: they are code-0 cells.
- **Reading:**
  - Partial readings also occur away from campus-wide gaps, as one-hour dips with no missing buildings.
  - Flag B does not cover them, and by D15 no rule is added.
  - Their size is small: 32 hours of the region series.
- **Paper:** §3 Data (limitation of the truth set); not a rule.

### F21 — 17 campus-dip hours C (23 before D19); in them, most buildings dip together — *solid* (counts); *provisional* (reading)
- **Evidence (`results/nb2_versions/c_hours.csv`, Eq. 3c, D17):**
  - C = 23 h. 17 are outside campus-wide gap hours. 6 are G hours at the edges of gap episodes:
    2016-03-23 16:00 (G1), 2016-05-23 02:00 (G2), 2021-04-21 08:00 and 09:00 (G3), 2021-05-18 19:00 and
    2021-05-19 09:00 (G4 = K1).
  - The 17 C hours outside G are all drop-check hours (F20). Of the other 15 drop-check hours, 2 are B hours and 13
    fail condition (b): a neighbouring hour is also low.
  - In the 17 C hours outside G, the share of active buildings whose own reading is more than 50 % below their
    reading a week earlier is 39.7–95.8 % (median 90.6 %). Examples: 2017-12-22 20:00, 135 of 143 (94.4 %);
    2022-02-09 06:00, 134 of 146 (91.8 %); 2020-09-29 10:00, 58 of 146 (39.7 %).
  - At most 3 buildings are missing in any of these 17 hours.
- **Reading:**
  - A C hour is a campus-wide event: most meters drop at once for one hour. It is not the failure of one meter.
  - Whether it is a recording artefact (e.g. a partial logger read) or a real short outage cannot be told from the
    data. C hours are kept as *questionable*, never "wrong" (D17).
  - The 6 C hours inside gap episodes come from the literal rule (no condition on G). In them, the few buildings with
    a reading also leave the truth set, e.g. 59 comparable buildings at 2016-05-23 02:00.
- **Update (D19, 2026-12-05):** C is no longer assigned to G hours. C = 17 h: the 17 hours above outside G
  (`c_hours.csv`; NB2 check `C_equals_D17_rule_outside_G`). G hours now leave the truth set themselves. Truth cells at
  G hours: Electricity 77, PV 26, Cooling 44, Heat 11 (`truth_removed_by_G`); all lie in the 6 G hours that were C
  hours before, so the truth totals are unchanged (F24). The other 13 G hours (inside K1) hold no truth cell.
- **Paper:** §3 Data (Q family, truth set); limitation.

### F22 — BDG2's own cleaning code differs from the guide's description of "BDG2-style" cleaning — *solid* (code text); *provisional* (which output was released)
- **Evidence:** the BDG2 repository's notebooks, read on 2026-12-05 (master branch;
  `notebooks/05_Anomaly-detection.ipynb`, `notebooks/10_Cleaned-dataset.ipynb`; the Nature paper page redirected to a
  login page and was not read).
  - **Outliers:** R package AnomalyDetection, `res = ad_ts(df, max_anoms=0.02, direction='both')`, after
    `na.omit`; other parameters are the package defaults.
  - **Electricity:** every zero reading becomes NaN (`meter.replace(0, np.nan)`).
  - **Other meters:** zero runs "longer than 24 continuous hours" become NaN; as coded (`cnt > 24` with `cnt` = run
    length − 1 and a half-open interval) a run needs at least 26 zeros.
  - **Order:** zero rules first, then outliers; but the outlier step re-reads the raw file, so outliers are detected
    on the raw data, not on the zero-cleaned data. Outliers are marked with the value 9999 and then set to NaN.
  - Values are removed (NaN), never filled. The notebook does not say which of its two outputs (`_cleaned.csv`,
    `_cleaned1.csv`) is the released file.
- **Reading:**
  - Guide §7 describes V3 as "S-H-ESD outliers and zero runs ≥ 24 h become NaN". V3 follows that text (D18), with
    BDG2's `max_anoms` and `direction`.
  - A V3 closer to BDG2's code would also remove every Electricity zero and use > 24 h runs. This is open for the
    author, and matters again for NB6 (C-BDG2 cleaner).
- **Update (D22, 2026-12-05), read from the pinned release (Zenodo v1.0, D12; folder
  `buds-lab-building-data-genome-project-2-3d0cbaf`), the same code as above:**
  - `removeZeroGaps` removes ts_from ≤ t < ts_to, where ts_to is the row that ended the run, so the whole run goes; a
    run that reaches the last row keeps its last zero. A NaN ends a run.
  - The zero-gap loop over the non-Electricity meters runs on `files[0:1]` as saved (one file).
  - `removeAnoms` re-reads the raw meter file, reads the anomalies from `data/meters/screening/anomalies/<meter>_anoms.csv`
    (written by notebook 05), sets those cells to 9999, then replaces every 9999 in the file with NaN, and writes
    `<meter>_cleaned1.csv`.
  - Notebook 05 runs S-H-ESD on `data/meters/processed/*_units.csv`. These files are not in the release, and no
    released notebook writes them.
  - The released `_cleaned` files match the outlier output (`_cleaned1`), not the zero rules (F25).
  - V3 now follows the code (D22); the R package source was read for `ad_ts` (`src/cbdg2.py` docstring).
- **Paper:** §4 Methods (V3, C-BDG2); transfer protocol.

### F23 — The versions keep every truth cell, but the V1 aggregate rule leaves most aggregate hours missing — *solid*
- **Evidence (`results/nb2_versions/versions_counts_*.csv`, `summary.json`; all 45 NB2 checks true):**
  - **Truth cells (M = 1)** are the same in V0, V1 and V2: Electricity 10,793,710; PV 3,489,761; Cooling 6,817,722;
    Heat 3,429,639 (of 11,596,536 building cells each).
  - **V1 aggregates** (sum only when every member is present or not installed; D18) are missing in most hours:
    Electricity Total 63,657 of 78,888 h (80.7 %), CN03 55,593 h; Cooling Total and CN03, and Heat Total, CN03 and
    CN04, in every hour. V3 is similar or larger (Electricity Total 70,193 h).
  - Causes: for Electricity, interior raw gaps and Z cells of any one member (e.g. K5, 23,289 h in four CN03
    buildings); for Cooling and Heat, the columns whose readings HEEW deleted (code 4, NaN in V1; F14).
  - **Aggregate truth hours** (every member M = 1 or NI, not B or C): Electricity Total 12,856 h (16.3 %),
    CN01 64,329, CN02 45,437, CN03 19,855, CN04 47,856; Cooling and Heat Total 0.
  - **V2 aggregates** (R7) are missing in 44 h for every variable and aggregate: the 31 B and C hours and 13 hours
    inside K1 where no member has a value and the gap is longer than 3 h. Heat CN04 is missing in every hour (no
    member with a value). Hours with completeness < 1: Electricity Total 23,083; Cooling and Heat Total 78,844.
  - **V2 fills (R6, S):** Electricity 1,118 cells; PV 206; Cooling 4,838; Heat 212. Weather (R8): 81–88 of the 187
    missing hours per column are filled.
  - **R5** removes 7 cells (`r5_outliers.csv`), checked by eye: a sentinel (BN147 Electricity, 1.29e36); a one-hour
    spike of 7,498.9 kW between zeros (BN078 Electricity, 2022-12-06 14:00; the column's next largest reading is
    117.7 kW); and a 5-hour block of 6.4–12.0 mmBTU in BN078 Heat (2021-07-02 10:00–14:00), a column whose positive
    readings have p99.9 = 0.11. The block is smooth, so R5's "gross outlier" label is uncertain for those 5 cells.
  - **V3** removes, beyond V1: zero runs ≥ 24 h — Electricity 636, PV 15,322, Cooling 755,994, Heat 973,856 cells;
    S-H-ESD — Electricity 76,993 (142 buildings), PV 67,769, Cooling 30,168, Heat 21,413. Most of these are truth
    cells (e.g. Electricity S-H-ESD 71,685).
- **Reading:**
  - The truth set does not depend on the version, as designed: E^meas is the same in every comparison.
  - Taken literally, the §7 V1 rule makes aggregate-level work on V1 and V3 rest on few hours (Electricity) or none
    (Cooling, Heat Total). This is a consequence of the rule, not of the data alone; options are listed in D18 for
    the author.
- **Update (2026-12-05):** the aggregate counts, Magg and the V3 numbers above are superseded by F24 (D19, D20, D22).
  **D21:** the 5 BN078 Heat cells (2021-07-02 10:00–14:00) are HEEW code 3 cells (replaced values; `code_m` = 3 in
  `r5_outliers.csv`), not truth cells. R5 removes them as written; the truth set does not change.
- **Paper:** §4 Methods (versions); Tab 3.

### F24 — After D19–D22: EX members bring Cooling and Heat aggregates back in V1; Electricity Total still fails the V1 fold rule — *solid* (counts)
- **Evidence (`results/nb2_versions/`: `versions_counts_*.csv`, `ex_members.csv`, `v1_aggregate_folds.csv`,
  `v3_removals.csv`; NB2 checks all true):**
  - **Truth cells (M = 1)** are unchanged by D19 and the same in V0, V1 and V2: Electricity 10,793,710; PV 3,489,761;
    Cooling 6,817,722; Heat 3,429,639 (F21 update). With a value in V3: 10,697,203; 3,411,390; 6,041,181; 2,438,176.
  - **EX members** (D20): Cooling 11 (BN037, BN050, BN082, BN106, BN107, BN108, BN109, BN110, BN111, BN112, BN113);
    Heat 25 (BN037, BN038, BN044, BN047, BN050, BN055, BN058, BN072, BN074, BN082, BN087, BN088, BN093, BN105,
    BN106, BN107, BN108, BN110, BN111, BN112, BN113, BN120, BN133, BN136, BN147); Electricity and PV none.
  - **Aggregate hours missing, Total / CN01 / CN02 / CN03 / CN04** (of 78,888):
    - V1: Electricity 63,657 / 14,557 / 33,036 / 55,593 / 27,610; PV 59,582 / 464 / 7,747 / 41,487 / 27,898;
      Cooling 31,077 / 177 / 14,188 / 23,262 / 1,936; Heat 2,294 / 43 / 45 / 2,294 / 0.
    - V2: 39 or 40 hours for every variable and aggregate (B and C hours, and K1 hours with no member value and a gap
      > 3 h).
    - V3: Electricity 74,593 / 15,189 / 39,418 / 71,695 / 32,307; PV 64,785 / 2,009 / 8,687 / 46,639 / 36,887;
      Cooling 78,888 / 11,676 / 65,192 / 78,888 / 29,098; Heat 78,888 / 5,342 / 15,644 / 78,888 / 0.
    - V0: 0. Heat CN04 is not installed in every hour in all versions (all its members are −1 in V0, or EX).
  - **Aggregate truth hours Magg, Total / CN01 / CN02 / CN03 / CN04:** Electricity 12,856 / 64,329 / 45,437 /
    19,855 / 47,856; PV 13,118 / 78,424 / 70,308 / 37,261 / 37,100; Cooling 30,154 / 78,711 / 50,464 / 45,187 /
    69,026; Heat 45,630 / 56,462 / 78,740 / 45,684 / 0. Before D20: Cooling and Heat Total and CN03 had 0.
  - **V2 hours with completeness < 1 (Total):** Electricity 23,088; PV 66; Cooling 31,038; Heat 2,260.
  - **V1 fold rule (D20; ≥ 50 % of training-period hours present), aggregates that pass:**

    | Variable | dev (2014–16) | test 2018 | test 2019 | test 2020 | test 2021 | test 2022 |
    |---|---|---|---|---|---|---|
    | Electricity | CN01, CN02, CN04 | CN01–CN04 | CN01, CN02, CN04 | CN01, CN02, CN04 | CN01, CN02, CN04 | CN01, CN02, CN04 |
    | PV | CN01, CN02, CN03 | CN01, CN02, CN03 | CN01–CN04 | CN01–CN04 | CN01–CN04 | CN01–CN04 |
    | Cooling | CN01, CN02, CN04 | CN01–CN04 | CN01–CN04 | CN01–CN04 | Total, CN01–CN04 | Total, CN01–CN04 |
    | Heat | Total, CN02, CN03 | Total, CN02, CN03 | Total, CN02, CN03 | Total, CN01, CN02, CN03 | Total, CN01, CN02, CN03 | Total, CN01, CN02, CN03 |

    Electricity Total never passes (present share 20.6–29.7 %); Electricity CN03 passes only in test 2018 (50.1 %);
    PV Total never passes (26.7–33.2 %); Heat CN04 never (not installed).
  - **V3 = C-BDG2 (D22), cells removed:**

    | Variable | zero rule | zero rule cells | S-H-ESD cells (buildings) | removed beyond V1 | truth cells removed: zero / S-H-ESD |
    |---|---|---|---|---|---|
    | Electricity | every zero | 343,770 | 51,606 (93) | 102,281 | 58,845 / 38,580 |
    | PV | zero runs cnt > 24 | 124,006 | 70,732 (45) | 80,189 | 15,316 / 63,670 |
    | Cooling | zero runs cnt > 24 | 1,479,442 | 60,617 (67) | 794,330 | 752,864 / 25,046 |
    | Heat | zero runs cnt > 24 | 2,682,112 | 67,709 (58) | 1,008,887 | 968,709 / 22,893 |
- **Reading:**
  - D19 changes no truth total: the G-hour truth cells were already removed as C hours.
  - Leaving EX members out restores V1 aggregates for Cooling and Heat; Electricity and PV have no EX member, so
    their V1 aggregates are unchanged.
  - Under C-BDG2, the zero-run rule removes the seasonal zero runs of Cooling and Heat members, so V3 Cooling and Heat
    Total and CN03 are missing in every hour. This follows from BDG2's rule applied to HEEW, not from the data alone.
- **Paper:** §4 Methods (versions, V1 fold rule); Tab 3.

### F25 — Our C-BDG2 reproduces the release's removals but removes more cells; the release did not clean most columns that start after 2016-01-01 — *solid* (counts); *provisional* (cause)
- **Evidence (`results/cbdg2_check/`; `tools/check_cbdg2.py`, `tools/diagnose_cbdg2.py`; BDG2 Zenodo v1.0, zip MD5
  checked):**
  - **Which output was released:** the released `<meter>_cleaned.csv` files keep every zero that S-H-ESD did not flag
    (Electricity: 1,115,924 zero cells kept), change no value and add none. For all 8 meters the best match is the
    outlier step alone (`_cleaned1`), not the zero rules (`_cleaned`) and not both (`agreement.csv`).
  - **Agreement of the outlier step with the release:**

    | Meter | cells with a raw value that agree | release removed | ours removed | in both | release's removals found | extra cells (ours) | columns identical |
    |---|---|---|---|---|---|---|---|
    | electricity | 99.98 % | 192,102 | 197,067 | 191,892 | 99.89 % | +2.58 % | 1,523 / 1,578 |
    | chilledwater | 99.94 % | 79,644 | 85,422 | 79,642 | 100.00 % | +7.25 % | 507 / 555 |
    | gas | 99.96 % | 44,494 | 45,417 | 44,411 | 99.81 % | +2.07 % | 167 / 177 |
    | hotwater | 99.92 % | 39,719 | 41,965 | 39,674 | 99.89 % | +5.65 % | 164 / 185 |
    | irrigation | 99.76 % | 7,755 | 8,731 | 7,543 | 97.27 % | +12.59 % | 31 / 37 |
    | solar | 100.00 % | 1,399 | 1,399 | 1,399 | 100.00 % | 0.00 % | 5 / 5 |
    | steam | 99.98 % | 59,909 | 61,149 | 59,872 | 99.94 % | +2.07 % | 349 / 370 |
    | water | 99.89 % | 29,591 | 32,287 | 29,580 | 99.96 % | +9.11 % | 130 / 146 |
  - **Causes, per differing column (177 of 3,053; `mismatch_causes.csv`, `mismatch_summary.json`):**
    1. *The release removed no cell in the column* (140 columns; 17,161 of our 19,424 extra cells, 88 %). All 140
       columns start after 2016-01-01 00:00. Of the 209 columns that start after that date, 21 have any removal in
       the release; of the 2,844 that start on it, 2,142 do. Whole site–meters have no removal: Swan chilledwater (20
       columns), electricity (19) and hotwater (16), Panther chilledwater (25), Shrew electricity (9).
    2. *MAD at rounding level* (20 columns; 2,218 extra cells, 563 missed): the residual's MAD is < 10⁻⁶ × the
       series' standard deviation (median share of the most common value 79.6 %, mostly zeros). Whether the ESD stops
       at once (MAD = 0) or runs to the 2 % cap, and which cells it takes, depends on rounding in the STL. In 5 of
       these columns the release removes 1–2 cells and we remove 291–350.
    3. *Edge of the detection* (17 columns; 45 extra, 37 missed): ordinary series that differ by a few cells.
- **Reading:**
  - Cause 1 cannot be explained from the release: notebook 05's input (`processed/*_units.csv`) is not released.
    The start-date pattern suggests that late-starting columns were not screened in the run that produced the
    release, but this is not verified. Cause 2 is numerical (STL rounding in R vs ours). Cause 3 is consistent with
    small STL differences.
  - Guide §3 says BDG2's cleaned version removes zero runs and Electricity zeros. The released files do not (only
    S-H-ESD removals). Not edited; for the author.
  - Agreement is not near total in the removal sets: stopped for the author's review before NB4 (D22).
- **Open for the author (options, no choice made):** keep C-BDG2 as coded (what BDG2's code does on its raw files);
  treat a MAD below a rounding threshold as 0 (cause 2); or limit the comparison to the columns the release screened
  (cause 1).
- **Paper:** §4 Methods (V3, C-BDG2 validation); transfer protocol; limitation.

### F26 — BDG2's documented and released cleaning differ, as HEEW's do — *solid*
- **Evidence:** F25 (`results/cbdg2_check/agreement.csv`, `removed_cells.csv`): BDG2's released cleaned files (Zenodo
  v1.0) remove S-H-ESD outliers only and keep every other zero (Electricity: 1,115,924 zero cells kept). BDG2's
  cleaning notebook in the same release (notebook 10, code and comments) also removes every Electricity zero and
  zero runs longer than 24 h on the other meters (F22). The release matches the notebook's outlier-only output
  (`_cleaned1`). The release README says only “cleaned meter data based on several filtering steps”. The BDG2 paper's
  description was not read in this session (its page redirected to a login page, F22); to check before the paper
  cites it.
- **Reading:** in both datasets the documented cleaning is not the cleaning in the files: HEEW's paper describes a
  CRAC stage that is not applied (F02); BDG2's cleaning notebook removes zeros that the released files keep. A user
  who describes either dataset from its documentation would misdescribe the data they trained on.
- **Paper:** §3 Data (both datasets); Discussion.

### F27 — A fully measured Electricity region total exists in 12,856 of 78,888 hours (16.3 %) — *solid*
- **Evidence (`results/nb2_versions/versions_counts_aggregates.csv`, `truth_hours_Magg`; D20 definition):** hours
  where every non-EX Electricity member has M = 1 or is not installed, not all are not installed, and the hour is not
  G, B or C: 12,856 of 78,888 (16.3 %). PV: 13,118 (16.6 %). V1 present share of the Electricity Total over the
  training periods: 20.6–29.7 %; it fails the 50 % rule in every fold (F24).
- **Reading:** a region total with no curated member is the exception, not the rule. At region level the training
  comparison is V0 vs V2, scored on Magg hours (D26).
- **Paper:** §3 Data; §4 Methods (region-level evaluation).

### F28 — The D25 gate fails because of the D24 guard; outside the guarded columns C-BDG2 reproduces the release almost exactly — *solid*
- **Evidence (`results/cbdg2_check/gate.csv`, `gate_unguarded.csv`, `summary.json`, `mismatch_causes.csv`;
  C-BDG2 under D23–D24; 2,913 columns the release cleaned, 140 excluded by D25):**
  - **D25 gate (stated before the rerun):**

    | Meter | cells with a raw value that agree | release's removals found | passes |
    |---|---|---|---|
    | electricity | 99.98 % | 97.37 % (187,046 / 192,102) | yes |
    | chilledwater | 99.75 % | 73.58 % | no |
    | gas | 99.45 % | 63.59 % | no |
    | hotwater | 99.38 % | 54.23 % | no |
    | irrigation | 98.73 % | 10.23 % | no |
    | solar | 99.50 % | 75.05 % | no |
    | steam | 99.84 % | 84.99 % | no |
    | water | 99.37 % | 51.61 % | no |
    | all | 99.81 % | 79.96 % (363,510 / 454,613) | no |

  - **The guard (D24)** gives no outliers in 337 of BDG2's 3,053 columns (electricity 23, chilledwater 68, gas 54,
    hotwater 61, irrigation 33 of 37, solar 1, steam 34, water 63). These columns hold 91,073 of the release's
    454,613 removals (20.0 %).
  - **Remaining differences by cause, cleaned columns:** guard_D24 282 columns (91,073 release removals not found,
    0 extra); margin 16 columns (38 extra cells, 30 missed). No other cause is left: the degenerate-MAD columns of
    F25 are all guarded now. The 118 uncleaned columns that still differ (13,136 extra cells) are excluded (D25).
  - **The guarded columns:** all 282 are more than 50 % one value (median 72.9 %; the value is 0 in 97.9 %); the
    unrounded residual MAD is at rounding level (median 4.7 × 10⁻¹³ of the series' standard deviation); in 92.9 % of
    them the release removed the 2 % cap (median 349 cells). R's ESD ran there on a MAD made of rounding noise.
  - **Information only (not the gate), cleaned columns without the guard (2,598):** 99.9998 % of cells with a raw
    value agree; 99.992 % of the release's removals are found (363,510 / 363,540); every meter type ≥ 99.97 %.
  - **HEEW (V3):** the guard applies to Electricity 0 of 146 columns with raw values, PV 1 of 46, Cooling 14 of 102,
    Heat 42 of 70 (`results/nb2_versions/v3_removals.csv`).
- **Reading:**
  - The port of S-H-ESD reproduces BDG2's released removals almost exactly wherever the guard does not apply.
  - The guard and the release disagree by construction: in mostly-constant columns the release's removals come from
    the ESD running on rounding noise up to the 2 % cap; the guard stops that. The D25 thresholds cannot be met with
    the D24 guard as specified.
  - Not near total as stated: **stopped for the author's review; NB3 not started** (D27 drafted only).
- **Open for the author (options, no choice made):** (a) keep the guard and exclude the guarded columns from the
  implementation check, as for the 140 uncleaned columns (the gate then passes, `gate_unguarded.csv`); (b) drop the
  guard to match the release (rounding decides those columns, F25 cause 2); (c) keep the guard and the gate as
  stated, and record the gate as failed by design.
- **Update (2026-12-05, D28):** the author dropped the guard (option b). The D25 gate then passes: 99.994 % of
  cells agree, 99.868 % of the release's removals found; the remaining differences are the rounding-level residual
  (21 columns, 2,225 extra and 570 missed cells) and 16 margin columns (38 / 30). See D28 and F29.
- **Paper:** §4 Methods (C-BDG2 validation); supplement table.

### F29 — Scale collapse: in mostly-zero columns both cleaning pipelines' scale estimate falls to 0, so real positive readings are treated as outliers — *solid* (counts); *provisional* (reading)
- **Statement (rewritten 2026-12-05 by the author's decision; replaces the first wording of the same day):** in
  mostly-zero columns the scale estimate of both pipelines falls to 0, so real positive readings are treated as
  outliers. HEEW's cleaning: Q75 = 0, so θ = 5 · Q75 = 0. S-H-ESD: the residual's MAD is 0 at the reading precision
  (a *near-constant* or *rounding-level* column, D28).
  - **HEEW removes every positive reading** in those columns.
  - **S-H-ESD removes the highest readings, up to its 2 % cap:** 100 % of its removals in these columns on HEEW and
    99.5 % of the release's removals on BDG2 are among the column's highest values; the release's include no zeros.
- **Evidence (`results/mostly_zero/summary.json`, `columns.csv`, `bdg2_columns.csv`; `tools/mostly_zero_columns.py`;
  HEEW V3 after D28; BDG2 Zenodo v1.0 release):**
  - **HEEW's cleaning (TCCA; F14):** columns with θ = 0 and positive readings: Electricity 0, PV 0, Cooling 13
    (138,426 positive readings), Heat 20 (151,738). F14: the zero-column rule then deletes 137,341 positive Cooling
    readings and all 151,738 Heat readings.
  - **C-BDG2 on HEEW (V3):** near-constant columns / of them at the 2 % cap: Electricity 0 / 0 of 146; PV 1 / 1 of
    46; Cooling 14 / 13 of 102; Heat 42 / 32 of 70. Every HEEW θ = 0 column is also near-constant for S-H-ESD:
    Cooling 13 of 13, Heat 25 of 25.
  - **What S-H-ESD removes there (HEEW):** PV 1,577, Cooling 21,377, Heat 54,517 cells, all among the column's
    highest values (value ≥ the column's (1 − cap/n) quantile). **Exception:** two Cooling columns that are
    99.97 % and 99.999 % zeros (BN110, BN055); there the highest values include zeros, and 2,925 of the removed
    cells are zeros. No other removal in these columns is a zero.
  - **BDG2's release:** 337 near-constant columns (315 cleaned by the release; 262 of those at the cap). Of the
    release's 91,073 removals there, **0 are zeros** and 90,594 (99.5 %) are among the column's highest values.
- **Reading:** a robust scale (Q75 for HEEW, the residual's MAD for S-H-ESD) is 0 when most readings are 0, so
  ordinary positive readings look extreme. The pipelines differ in extent: HEEW removes every positive reading (and
  then the column); S-H-ESD removes at most 2 % of the readings, the highest ones. The removed cells are valid raw
  readings, mostly the column's peaks.
- **Wording (author, 2026-12-05):** "scale collapse"; the earlier phrases "rounding noise" and "opposite directions"
  are dropped.
- **Paper:** Discussion; NB3, the mechanism behind the valid-reading removal rate (VRR, D31).
- **Third instance (added 2026-12-06, D41; F34):** the rejected candidate rule B (flag a reading above
  median + k·IQR of the building's positive valid raw readings) also collapses.
  - In Heat, BN074 and BN147 have positive readings with IQR = 0 (median 0.01), so the threshold equals the median.
  - The rule then flags every reading above it: 3,230 cells at both k = 20 and k = 50. All of them are code 4 (HEEW
    deleted them).
  - Source: `results/gross_faults/rule_b_iqr0.csv`, `rule_iqr.csv`.

### F30 — NB3 smoke test (development seed 100): two limits of the measures as specified, and C-BDG2's false-outlier rate — *solid* (limits, by construction); *provisional* (rates: one seed)
- **Follow-up (2026-12-05):** the false-outlier rate is replaced by the valid-reading removal rate (VRR, D31), the
  first limit is handled by main results A and B (D32), and the holiday rule by D33. The numbers below are the smoke
  run's (files `smoke_*.csv` at commit 2add930).
- **Evidence (`results/nb3_injection/`; seed 100; injection in 2014–2017; D29):**
  - **Common cells are only in gaps ≤ 3 h.** C-lin fills only gaps ≤ 3 h (coverage 2.4–33.1 % of injected cells),
    so the common cells of D29d lie in the 1 h and 2–3 h bins; the 4–24 h and > 24 h bins have **no common cells**
    for any variable or rate (`smoke_fill_error.csv`). At 8 % these two bins hold 81–96 % of the injected cells
    (`smoke_gap_lengths.csv`). For longer gaps FE exists only on the cells filled by C-snaive and C-HEEW
    (information rows, `cell_set = snaive_heew_info`).
  - **C-HEEW's false-outlier rate is near 0 by construction on HEEW.** M = 1 requires code m = 0, a cell HEEW's own
    cleaning left equal to raw, and C-HEEW is that cleaning (D14). Re-run on the injected data it changes at most
    0.009 % of those cells (all years), only because the injection moves each column's Q75 and its neighbour fills.
    On HEEW this measure therefore cannot judge C-HEEW; on BDG2 (NB6) it can.
  - **C-BDG2's false-outlier rate** (M = 1 cells not injected, all years; 0.5 / 2 / 8 %): Electricity 0.32–0.33 %,
    PV 1.44–1.75 %, Cooling 0.36–0.37 %, Heat 0.64–0.67 %; in 2014–2017: 0.36–0.40 %, 2.46–3.02 %, 0.41–0.43 %,
    0.83–0.86 %. Not yet split by the F29 mechanism (rounding-level columns).
  - **Holiday tag:** fewer than 200 gaps at 0.5 % and 2 % for every variable (7–147 gaps); 406–646 at 8 %. Peak and
    season-edge tags have ≥ 266 gaps everywhere.
  - **Injection:** every target reached; the 0.5 % masks overshoot where one long gap ends the prefix (Electricity
    0.575 %, Heat 0.615 %); at 2 % and 8 % the realised rate is within 0.031 points of the target.
- **Reading:** both limits follow from the definitions, not from the data: the D29d common-cell rule restricts FE
  to short gaps, and the M = 1 truth set is defined by HEEW's own cleaning. They need the author's decision before
  seeds 101–104 (see the reply of 2026-12-05).
- **Paper:** §4 Methods (NB3 design), §5 Results (RQ5), threats to validity.
### F31 — NB3 development seeds (100–104): C-HEEW fills 1-h gaps like linear interpolation and most longer gaps better than the weekly seasonal naive, but gaps > 24 h in Heat and Electricity worse; re-run on HEEW it replaces 91–100 % of the code-3 readings and almost no M = 1 reading, while C-BDG2 removes 17–40 % of the code-3 readings and 0.3–1.7 % of the M = 1 readings — *provisional* (development seeds, 2014–2017)
- **Evidence (`results/nb3_injection/`, NB3 run 2026-12-05, 365 checks true; seeds 100–104; mean ± s.d. over seeds;
  `dev_pooled_*.csv`; tables in `docs/results_summary.md`):**
  - **Realised rates:** at 8 %, 8.001–8.045 % (mean per variable); at 2 %, 2.011–2.099 %; at 0.5 %, 0.511–0.647 %
    (max 0.838 %, Heat): a long gap can end the 0.5 % prefix far beyond its target.
  - **Main result A (gaps ≤ 3 h; 8 %; FE mean, all cells), C-lin / C-snaive / C-HEEW:** 1 h: E 0.416 / 1.123 / 0.390;
    PV 0.580 / 0.993 / 0.578; C 0.309 / 1.296 / 0.302; H 0.309 / 1.040 / 0.298. 2–3 h: E 0.566 / 1.041 / 0.784;
    PV 0.924 / 1.005 / 0.789; C 0.394 / 1.425 / 0.604; H 0.342 / 1.041 / 0.474.
  - **Main result B (all gaps; 8 %; FE mean, all cells), C-snaive / C-HEEW:** 4–24 h: E 1.147 / 0.866; PV 1.062 /
    0.753; C 1.365 / 0.671; H 0.794 / 0.442. > 24 h: E 1.203 / 1.476; PV 1.151 / 0.734; C 1.104 / 0.902; **H 1.023 /
    3.117** (medians 0.141 / 0.684). The order is the same on truth > 0 cells and on PV daytime cells.
  - **Coverage (8 %):** C-snaive 100 %; C-HEEW 99.78–100 %; C-lin 3.9–20.6 % (gaps ≤ 3 h only).
  - **VRR (all years, 8 %), total / M = 1 / code 3:** C-HEEW E 0.138 % / 0.001 % / 96.9 %; PV 0.444 % / 0.009 % /
    98.0 %; C 0.657 % / 0.008 % / 99.2 %; H 1.462 % / 0.000 % / 90.8 % (± 9.5 %). C-BDG2 E 0.376 % / 0.327 % / 34.2 %;
    PV 1.797 % / 1.730 % / 17.0 %; C 0.623 % / 0.366 % / 39.7 %; H 1.145 % / 0.664 % / 30.5 %. C0, C-lin, C-snaive: 0.
  - **Holiday (D33):** pooled holiday gaps at 0.5 % were below 200 for every variable (E 119, PV 165, C 174, H 192),
    so the targeted placement was used there (pooled after targeting: 200–263); at 2 % and 8 % ≥ 538. At 8 %, C-HEEW's
    FE on holiday gaps (main result B) is high in E (2.050 vs C-snaive 1.390) and H (3.161 vs 1.056).
  - **Reproducibility:** seed 100 reproduces the smoke run's masks (12 SHA-256 checks), fill errors and coverage
    exactly.
- **Reading:**
  - At 1 h C-HEEW and C-lin give nearly the same error: both average the two neighbouring hours (Eq. 5, k* = 1). At
    2–3 h C-HEEW is worse than linear interpolation except for PV, because inside a multi-hour gap the ±1 h pair is
    missing and Eq. 5 moves to ±24 h or further.
  - For gaps > 24 h in Heat and Electricity, C-HEEW is worse than the weekly seasonal naive. Which of its fill
    methods (Eq. 5 pairs or the random draw) causes this was not decomposed in this run.
  - The VRR split resolves F30's second limit: on M = 1 cells C-HEEW changes almost nothing (by construction), while
    on the code-3 cells it replaces 91–100 % of the valid readings it is re-run on. C-BDG2 removes a smaller share of
    the code-3 readings (17–40 %) but more M = 1 readings (0.3–1.7 %), mostly the highest values (F29).
  - Limits: development seeds and 2014–2017 only; one FE scale per building (Eq. 7); the holiday and > 24 h rows have
    large s.d. across seeds.
- **Paper:** §5 Results (RQ5), Tab 5 candidate; Discussion (F29 mechanism).

### F32 — NB3 test seeds (0–9, 2014–2022): the development-seed pattern repeats in nearly every seed, but no FE-mean difference survives Holm correction. C-HEEW's excess error on gaps > 24 h in Heat and Electricity comes from its random draw, which real HEEW fills use far more often than the injected gaps — *strong* (directions across seeds; the decomposition is exact; counts); *provisional* (significance; readings)
- **Revised 2026-12-06 (post-hoc reporting, D39):** Holm-adjusted p-values, the counterfactual decomposition and the
  real-data random-draw share were added. Each difference is now stated as a count of seeds, and a difference is
  called significant only at Holm-adjusted p < 0.05. The claims of the first version that no longer hold are listed
  below. The NB3 settings and test files are unchanged (D37).
- **Evidence (`results/nb3_injection/test_*`, NB3 test run 2026-12-06, 2,045 checks true; `posthoc_*`,
  `tools/nb3_posthoc.py`, 14 checks true; seeds 0–9; mean ± s.d. over seeds; tables in `docs/results_summary.md`):**
  - **Realised rates:** 8 %: 7.985–8.014 % (mean per variable); 2 %: 2.004–2.074 %; 0.5 %: 0.515–0.599 % (max
    0.734 %, Heat). Heat CN02 at 8 % stopped short in 5 of 10 seeds (6.03–6.58 %; D37).
  - **Statistics (post-hoc reporting):**
    - Paired Wilcoxon across seeds, with Holm adjustment within each family (comparison × rate × result; across
      variables, bins and subsets; FE-mean and FE-median tests in separate families).
    - With 10 seeds the smallest possible p is 2/1024 = 0.00195, and the families have 24–45 tests. Holm-adjusted
      p < 0.05 is therefore reachable only in a family of ≤ 25 tests.
    - **No FE-mean test reaches Holm p < 0.05.** The smallest Holm p is 0.053 in the result-A families and 0.088
      in the result-B families. Raw p < 0.05 held in 16–43 tests per family.
    - **FE median:** 18 tests reach Holm p = 0.047, all in the family C-HEEW vs C-lin, 8 %, result A (24 tests with
      a p). The C-HEEW median is above C-lin's at 2–3 h in Electricity, Cooling and Heat (0/10 seeds lower). It is
      below at 1 h (all cells) and 2–3 h in PV (10/10).
  - **Main result A (gaps ≤ 3 h), 8 %, all cells, FE mean C-lin / C-snaive / C-HEEW:**
    - **1 h:** E 0.436 / 1.173 / 0.382; PV 0.569 / 1.012 / 0.559; C 0.278 / 1.030 / 0.281; H 0.356 / 1.153 /
      0.333.
    - **2–3 h:** E 0.608 / 1.118 / 0.793; PV 0.901 / 1.018 / 0.724; C 0.362 / 0.993 / 0.519; H 0.395 / 1.123 /
      0.507.
    - **C-HEEW vs C-snaive:** C-HEEW lower in 8–10 of 10 seeds in every result-A row at every rate.
    - **C-HEEW vs C-lin at 2–3 h:** C-HEEW higher in E, C and H in 9–10 of 10 seeds at every rate. In PV it is
      lower in 8–10 of 10.
  - **Main result B (all gaps), 8 %, all cells, FE mean C-snaive / C-HEEW:**
    - **4–24 h:** E 1.196 / 0.857; PV 0.993 / 0.685; C 0.951 / 0.541; H 0.853 / 0.463. C-HEEW lower in 8–10 of
      10 seeds at every rate and subset.
    - **> 24 h:** E 1.337 / 1.464 (C-HEEW higher in 8 of 10 seeds); H 1.221 / 2.958 (9 of 10); PV 1.004 / 0.652
      (lower in 10 of 10); C 0.857 / 0.826 (lower in 9 of 10). At 0.5 % E and H are higher in 10 of 10 seeds.
  - **Decomposition of result B (post-hoc, exact; all cells):**
    - **Method.** C-HEEW* is C-HEEW with its random-draw cells replaced by C-snaive's values on the same cells.
      The method groups split the gap C-HEEW − C-snaive into additive parts. The FE of both cleaners is rebuilt from
      the groups to < 1e-9.
    - **Electricity > 24 h.** C-HEEW* is 1.263 / 1.296 / 1.267 at 0.5 / 2 / 8 %, against C-snaive 1.177 / 1.362 /
      1.337 and C-HEEW 1.585 / 1.612 / 1.464. Replacing the random draw closes 79 %, 126 % and 155 % of the mean gap.
      Above 100 %, C-HEEW* is below C-snaive. Random-draw cells are 9.6–14.8 % of the bin. C-HEEW's ±24/168/720 h
      fills add 22 % at 0.5 %; at 2 % and 8 % they reduce the gap (−25 % and −51 %).
    - **Heat > 24 h.** Replacing the random draw closes 95–98 % of the gap. C-HEEW* is 2.037 / 1.644 / 1.301,
      against C-snaive 1.965 / 1.600 / 1.221 and C-HEEW 3.560 / 3.368 / 2.958. Random-draw cells are 56–63 % of the
      bin.
      - Replacing the ±24/168/720 h fills closes 3–5 %.
      - With both groups replaced, C-HEEW equals C-snaive within 0.004.
    - **Heat, all bins pooled.** Replacing the random draw closes 112–187 % of the gap. C-HEEW* is 1.346 / 1.084 /
      0.719, against C-snaive 1.451 / 1.228 / 0.991. Replacing the ±24/168/720 h fills changes the gap by −5 to
      −53 %, because those fills are better than C-snaive's on the same cells.
    - **Seeds.** Shares come from the seed means. The gap is positive in 8–10 of 10 seeds in these rows.
  - **Fill-method split, 8 % (D36 setting 14):** random draws are 3.95 % of E, 0.20 % of PV, 1.74 % of C and
    19.65 % of H injected cells (all bins); 55.6 % of Heat > 24 h. On those cells C-HEEW's FE is 3.33–4.47, against
    C-snaive's 0.94–3.35 on the same cells.
  - **Real fills vs the injection (post-hoc; `posthoc_random_draw_share.csv`):**
    - **Shares.** The random draw makes 47.9 % (E), 36.9 % (PV), 37.0 % (C) and 36.4 % (H) of real fills (published
      codes 1–3, building columns), against 3.95 %, 0.20 %, 1.74 % and 19.65 % of injected cells at 8 %.
    - **Within the same length bin** the real share is higher in every variable and bin, except the 1-h bins of Heat
      and PV, where both are ≤ 0.03 %. For example, at 4–24 h it is 31–42 % real against ≤ 0.23 % injected; at > 24 h,
      E 66.4 % against 9.6 % and H 62.1 % against 55.6 %.
    - **Why no pair (TCCA tries ±1, 24, 168, 720 h in time order).** For 58.5 % (E), 100 % (PV), 77.2 % (C) and
      70.1 % (H) of real random-draw cells, the cell 720 h later was itself removed or missing in another gap. A run
      reaching ≥ 720 h ahead explains 36.3 / 0 / 18.7 / 16.9 %, and the series start or end 5.2 / 0 / 4.1 / 13.1 %.
    - **The removed neighbours** are error codes (code 2: 81.2 % of E and 51.9 % of C random-draw cells) or readings
      above θ (code 3: 100 % of PV and 92.9 % of H).
    - **θ = 0 columns** hold 11.5 % of Cooling's random-draw cells. Heat's 25 θ = 0 columns hold no code 1–3 cell.
      E and PV have none.
    - **Gap length.** Filled cells in runs > 720 h: real 24.5 / 0 / 6.8 / 12.4 % against injected events 7.3 / 0 /
      2.7 / 28.7 %.
  - **Coverage, VRR, hard-case tags:** unchanged from the first version.
    - **Coverage, 8 %:** C-snaive 100 %; C-HEEW 99.90–100.00 %; C-lin 3.6–20.0 %.
    - **VRR, C-HEEW, total / M = 1 / code 3:** at 0.5 %, 0.140–1.569 % / 0.000–0.002 % / 99.6–99.7 %. At 8 % the
      code-3 VRR is 82.0–94.0 % and the M = 1 VRR at most 0.040 %.
    - **VRR, C-BDG2:** total 0.38–1.52 %, M = 1 0.33–1.46 %, code 3 16.7–39.7 %.
    - **Holiday tag, 8 %, result B, C-snaive / C-HEEW:** E 1.588 / 1.929; H 1.397 / 3.235.
- **Claims of the first version (commit 0d09220) that no longer hold at Holm-adjusted p < 0.05 (FE mean):**
  1. "C-HEEW is lower than C-snaive in every result-A cell at every rate, p ≤ 0.014." It is still lower in 8–10 of 10
     seeds in every row, but no row is significant after Holm (smallest Holm p 0.053).
  2. "C-HEEW vs C-lin at 2–3 h: higher in E, C and H (p ≤ 0.006), lower in PV (p ≤ 0.014)." This does not hold on
     the FE mean. It holds on the FE median at 8 % only (Holm p = 0.047).
  3. "1 h C-HEEW vs C-lin at 8 %: E lower (p = 0.020), PV lower (p = 0.002), H lower (p = 0.037)." This does not
     hold. PV 1 h, all cells, holds on the FE median at 8 % (Holm p = 0.047).
  4. "4–24 h: C-HEEW lower than C-snaive at every rate and subset, p ≤ 0.020." Not significant after Holm (Holm
     p ≥ 0.088).
  5. "> 24 h: E higher (p = 0.027), H higher (p = 0.004), PV lower (p = 0.002), C on truth > 0 lower (p = 0.002)."
     Not significant after Holm.
  6. "All bins pooled: PV and C lower at every rate; E lower at 8 % (p = 0.002); H higher at every rate."
     Not significant after Holm.
  7. "Development vs test: Cooling 8 % truth > 0 1 h, C-HEEW higher (p = 0.037); PV 8 % truth > 0 1 h, C-HEEW lower
     (p = 0.002)." Not significant after Holm.
- **Compared with the development seeds (F31, 2014–2017; sign of the FE-mean difference):**
  - **C-HEEW vs C-snaive:** 209 of 216 rows keep their direction. The 7 that change have raw p ≥ 0.105: Cooling
    > 24 h at 0.5 % and 2 %; Electricity pooled over bins at 0.5 % and 2 %; Heat pooled, truth > 0, 8 %.
  - **C-HEEW vs C-lin:** 74 of 81 rows keep their direction. The 7 that change are all 1-h rows with an absolute
    difference ≤ 0.013.
- **Reading:**
  - **Where C-HEEW gains.** Its advantage over the seasonal naive comes from its ±1 h and ±24/168/720 h
    interpolations.
  - **Where it loses.** Its excess error on gaps > 24 h comes from the random draw (Eq. 6, label 5).
    - Without the random draw, C-HEEW* is close to the seasonal naive on Heat > 24 h. On Electricity > 24 h at 2 %
      and 8 % it is below the naive.
    - In Heat the ±24/168/720 h fills add 3–5 % of the gap.
    - A random draw is an imputation, not an hour-by-hour estimate, so its pointwise error is expected to be high.
  - **Real fills.** They use the random draw 1.9 (H) to 184 (PV) times as often as the injected gaps at 8 % (by variable, all bins).
    The cause is mostly where real gaps sit, not how long they are: next to other removed or missing readings, such as
    recurring error codes in E and C and recurring readings above θ in PV and H. Injected gaps sit in stretches where
    every community member is measured.
  - **Caveat.** The random draw has C-HEEW's highest error in the injection, so the injection likely understates
    C-HEEW's error on real fills. That error cannot be measured for codes 1–2, which have no truth. Code 3 is E^rep,
    scored in NB4/NB5.
  - **Statistics.** With 10 seeds, the exact Wilcoxon test and families of 24–45 tests, no FE-mean difference can
    reach Holm p < 0.05. The consistency across seeds (8–10 of 10 in most rows) is descriptive.
  - **Limits:**
    - FE is scaled by one weekly-naive MAE per building (Eq. 7).
    - Heat CN02 at 8 % is below target in 5 seeds.
    - The holiday and > 24 h rows have large s.d. across seeds.
    - The study covers HEEW only; the C-HEEW vs C-BDG2 comparison on BDG2 is NB6.
- **Paper:** §5 Results (RQ5), Tab 5 (test seeds), Tab S-rd (random-draw share, real vs injection); Discussion
  (random-draw mechanism; F29 for C-BDG2; statistical power of 10 seeds).

### F33 — NB4 smoke test (development fold, Electricity buildings, h = 1): V1 keeps the raw readings that HEEW replaced, and one building's high readings dominate V1's 2017 series-mean MASE; they are not above the community total, which moves with them; their status is undetermined, and the V1 penalty there is evaluation contamination — *solid* (counts); *provisional* (scores: one variable, one horizon, the selection year)
- **Source:** `results/nb4_forecast/smoke_*` (`notebooks/NB4_smoke.ipynb`, 2026-12-06) and `smoke_diagnostics.json`
  (`tools/nb4_smoke_diag.py`); numbers in `docs/results_summary.md` (NB4 smoke test). Design D38 (proposed).
- **Scores on 2017** (139 buildings, LightGBM, seeds 0–4; guide scale):
  - E^all (published truth): 0.412 (V0) vs 0.619 (V1) series mean; medians 0.393 vs 0.394.
  - E^meas (raw truth): 0.408 vs 0.419; medians 0.391 vs 0.387.
  - E^rep (raw truth, 7 buildings, 1,572 cells): pooled 167.6 (V0) vs 44.1 (V1); V1 is lower in all 7 buildings.
  - E^del: no cell to score in 2017.
  - Seed s.d. ≤ 0.001 on E^all and E^meas, so the version gaps are not seed noise. Both versions selected the same
    configuration.
- **One building drives the V1 − V0 gaps.** BN139 carries 91.5 % of the per-building V1 − V0 sum on E^all (seed 0).
  - In 2017 it has 635 code-3 cells whose raw readings are 47–664 times its scoring scale (median 388).
  - V1 and V2 keep all of them as targets and inputs: V1 masks only v = 0, code 4 and Z, and R5 flags none of
    BN139's 2017 cells.
  - 2,737 of its 8,119 measured cells in 2017 lie within 24 h after one of these readings.
  - Without BN139 (seed 0): E^meas 0.408 (V0) vs 0.404 (V1), and V1 is lower in 91 of 139 buildings; E^all 0.412 vs
    0.429.
- **Reading (provisional).**
  - At h = 1, a model trained on V1 follows the raw spikes through its lag inputs.
  - Scored against published values (E^all), it is penalised on the hours HEEW replaced and on the hours after them.
  - Scored against raw values (E^rep), it is closer than V0, partly because runs of code-3 cells put the spike in the
    previous hour's input. This is mechanical at h = 1, and day-ahead may differ.
  - The series mean is sensitive to a single building; D38 open point 3 proposes reporting the median and the
    leave-one-building-out range next to it.
- **Limits:**
  - 2017 is the selection and early-stopping year, so these are not out-of-sample scores.
  - One variable, one level and one horizon.
  - The per-building values are seed 0 only.
  - Whether BN139's readings are real load or meter faults is undetermined (D41); see the revision below.
- **Paper:** none yet; input to D38 (NB4 design) and to the discussion of V1/V2 as "raw" training versions.
- **Revised 2026-12-06 (gross-fault reading; F34, `results/gross_faults/`, Fig S-bn139):**
  - **BN139's code-3 readings:** 5,151 cells (2014–2022) in 1,241 runs of 1–8 h. The raw values are 9.3–179.3 kW
    (median 128.5 kW). The building's usual reading is about 1.2 kW (positive readings: median 1.24 kW, Q75 1.86 kW).
    TCCA's θ = 9.3 kW = 5 × Q75, so HEEW replaced every reading above 9.3 kW, with published values of 0.09–8.8 kW.
  - **They are not readings above the community total.** In every one of the 5,091 hours with a valid CN04 total, BN139
    is below it. The CN04 raw measured total at those hours is 240–4,395 kW (median 1,364 kW), and BN139's median
    share of it is 8.2 %. Rule A flags none of them. Rule B flags 4,955 (k = 20) and 4,417 (k = 50).
  - **The CN04 total moves with them.** CN04's step is compared with its usual change at the same hour of day.

    | | Runs | BN139 step | CN04 step beyond its usual change | r across runs |
    |---|---|---|---|---|
    | Start of a run | 1,226 | +87.6 kW | +98.2 kW | 0.70 |
    | End of a run | 1,226 | −79.3 kW | −94.8 kW | 0.14 |

    The raw CN04 step at run starts is positive in every year from 2014 to 2022 (21.4–181.7 kW, against BN139's
    50.2–120.1 kW). It is smaller than BN139's step only in 2016 (21.4 vs 53.4 kW). The run ends correlate
    weakly (r = 0.14); on average CN04 still falls by about BN139's step.
  - **Status: undetermined (author, 2026-12-06, D41).**
    - The CN04 co-movement does not separate real load from a shared metering chain. CN04 would also step with BN139
      if the source built its total from meters that include BN139's.
    - The readings are neither called faults nor real peaks. Most runs start at hours 17–19 and 5 of the file time
      stamps.
    - E^rep scores forecasts against them (D34); NB5 reports E^all, E^meas and E^rep with and without BN139 (D41).
  - **Evaluation contamination (author, 2026-12-06):**
    - The V1 penalty on E^all at BN139 is an instance of evaluation contamination. A model trained on raw data
      follows these readings through its inputs, and is scored against HEEW's replacements of them.
    - At BN139, E^all MASE (seed 0) is 0.584 when trained on V0 and 26.729 when trained on V1.

### F34 — Gross-fault candidates on HEEW (before any R5 change): rule A (part > whole) finds no building-side fault in Electricity or PV; rule B (median + k·IQR) mostly re-finds HEEW's code-3 readings in a few buildings and, in Heat, flags two near-constant columns — *solid* (counts); *provisional* (readings)
- **Source:** `results/gross_faults/` (`tools/gross_fault_rules.py`, 2026-12-06, 14 checks true); numbers in
  `docs/results_summary.md` (Gross-fault candidates). Analysis only; no version changed (the author chooses the R5
  revision, D40).
- **Rule A** (reading > the community's raw measured total, total valid and > 0):
  - **Electricity:** 62 cells in 12 buildings (BN147: 44). All are code 0 (HEEW kept them); none is code 3 or R5. In
    93.5 % of them the community total is below half its usual value at the same hour (median 0.37): the total dips,
    not the building.
  - **PV:** 5,949 cells in 8 buildings (BN002: 5,223); 5,803 are code 0 and 146 code 3. The building / total ratio has
    a median of 1.001, and 93.5 % are within 5 %. These buildings' PV readings are nearly the whole community PV total.
  - **Cooling and Heat (information only, F07):** 36,447 cells in 22 buildings and 539 cells in 10 buildings (all of
    them in 2022). This reflects the coverage of the measured totals.
- **Rule B** (k = 20 / k = 50):

  | Variable | Cells | Buildings | Mostly | Note |
  |---|---|---|---|---|
  | Electricity | 5,084 / 4,418 | 3 / 2 | code 3: 5,077 / 4,418 (33.6 % / 29.3 % of all code-3 cells) | BN139 4,955 / 4,417; BN121 128 / 0; BN078 1 / 1 |
  | PV | 1 / 0 | 1 / 0 | — | — |
  | Cooling | 924 / 279 | 11 / 4 | code 3: 849 / 261 (code 4: 75 / 18) | — |
  | Heat | 3,401 / 3,294 | 9 / 5 | — | 3,230 come from BN074 and BN147 |

  - BN078's Electricity cell is the only R5 flag on a valid Electricity reading.
  - BN074 and BN147 (Heat): their positive readings have IQR = 0 (median 0.01), so the threshold equals the median.
    The flagged cells there are code 4: HEEW deleted them.
  - Rule B flags all 5 Heat R5 cells (BN078).
- **Overlap of A and B:** none in Electricity, PV or Heat; 108 cells in Cooling (BN034). So B flags without A: all of
  B in Electricity, PV and Heat, and 816 / 182 cells in Cooling.
- **Current R5** (> 10 × p99.9, and sentinels): 2 Electricity cells (1 sentinel ≥ 1e7, 1 valid in BN078) and 5 Heat
  cells (BN078); none in PV or Cooling.
- **Reading (provisional):**
  - Neither rule finds a building-side gross fault in Electricity or PV that R5 misses.
  - Rule A, as stated, marks hours where a community total dips, or where one building is its community's PV total.
  - Rule B mostly re-finds HEEW's code-3 readings in BN139 and BN121. For BN139, the community total moves with them
    (F33 revision).
  - Rule B is not defined for near-constant columns (IQR = 0) without a guard.
- **Limits:**
  - The Cooling and Heat totals do not cover the buildings (F07).
  - "Usual" is the median total at the same hour on the 14 days either side.
  - There is no ground truth for gross faults.
  - BN121 was not examined beyond its counts.
- **Paper:** §3 Data (what can and cannot be said about gross faults); §4 Methods (R5); Fig S-bn139.
- **Decision (2026-12-06, D41):** both rules are rejected and R5 stays unchanged.

### F35 — E^del-col on HEEW is almost all zero readings: in every evaluation year, HEEW's whole-column deletions (EX) read 0 in Cooling and mostly 0 in Heat — *solid* (counts); *provisional* (reading)
- **Source:** `results/nb4_forecast/edel_split_counts.csv` (`tools/nb4_universe.py`, run after the D47 rebuild,
  2026-12-06); numbers in `docs/results_summary.md` (D47 rebuild). Found by a code-check run of the development-fold
  report (naive and Ridge only), in which the seasonal naives had no error on the Cooling E^del-col series.
- **Cooling:** the 11 EX columns of the universe read 0 in every hour of every evaluation year, 2017–2022
  (96,173–96,624 cells per year, all 0). They are in the universe because they have positive readings in the
  training years, e.g. BN037 (maximum 1,307) and BN106 (F14: 10,012 positive hours deleted).
- **Heat:** 19 (2017) or 20 (2018–2022) EX columns in the universe. 83–96 % of the E^del-col cells are 0 (2017:
  144,743 of 166,426; 2022: 167,999 of 175,197). 10–13 columns read 0 all year. The largest reading per year is
  0.43–4.24.
- **E^del-cell** (Electricity, Cooling, 2018–2022): no cell is 0.
- **Consequence:** in the evaluation years, E^del-col mostly asks whether a model trained on V1–V3 forecasts 0 for a
  meter that reads 0. A forecast of 0 is exact there, and the MASE scale of these columns comes from their earlier,
  non-zero readings (D47 e). So E^del-col says little about forecasting the readings HEEW deleted while the meters
  were active. Those readings are in the training years, where they now enter V1–V3 as training data (D47).
- **Reading (provisional):** the zero runs look like idle or disconnected meters. The data cannot say why HEEW deleted
  the columns.
- **Options for the author:** (a) keep E^del-col and report its zero share next to it; (b) score E^del-col only on
  cells with a positive raw reading, or only on columns not all zero in the evaluation year; (c) report E^del-col for
  V1–V3 as a coverage check only, like V0's. **Resolved by D48 (2026-12-06):** coverage is the headline E^del-col
  result; accuracy is a secondary row, scored only on cells with a positive raw reading (a form of b), with the cell
  count; "no positive cells" for Cooling.
- **When the deleted readings were positive (added 2026-12-06, D48;** `results/nb4_forecast/ex_column_positive_years.csv`,
  `tools/nb4_universe.py`**):** year range of the positive valid raw readings per EX column.
  - *Cooling (11 EX columns):* every positive reading is in 2014–2016. BN037, BN050, BN082 and BN106: 2014–2015;
    BN107, BN108, BN109, BN111, BN112 and BN113: 2014–2016; BN110: 2015 only (21 hours). The columns read 0
    afterwards, so the evaluation-year cells are all 0 and E^del-col has no positive cell in any evaluation year. The
    zeros also set each column's 75th percentile to 0: Q75 of the valid raw readings over 2014–2022 is 0 in all 11
    Cooling and all 25 Heat EX columns (`q75_valid_raw`), so the TCCA threshold θ = 5 · Q75 (Eq. 5) is 0 there.
    The large readings are in BN037 (maximum 1,307.39), BN106 (525.60) and BN082 (155.14).
  - *Heat (25 EX columns):* 8 columns end in 2015 (BN037, BN050, BN055, BN082, BN087, BN105, BN106, BN110), BN136 in
    2014 and BN093 in 2016. 10 columns have positive readings in an evaluation year: BN072 (to 2018), BN044 (to 2020),
    BN120 (to 2021), BN038, BN047, BN058, BN074, BN088 and BN147 (to 2022), and BN133 (2017–2022 only). 5 columns
    (BN107, BN108, BN111, BN112, BN113) have no positive reading at all and are in no fold's universe.
  - E^del-col cells with a positive raw reading (universe buildings): Cooling 0 in every evaluation year; Heat 21,683
    cells in 9 buildings (2017) down to 7,198 cells in 7 buildings (2022) (results_summary, D48).
  - *Consequence:* the deletion of the Cooling EX columns removes training data from V0 (2014–2016) and nothing that
    can be forecast in an evaluation year. In Heat it does both: it removes training data and the positive readings
    of 10 columns in the evaluation years.
- **Paper:** §5 Results (E^del), §6 Limitations.

### F36 — NB4 development fold (train 2014–2016, score 2017 = the selection year): LightGBM has the lowest median in every building row of E^meas and E^all; V0-, V1- and V2-trained models are close on E^meas and E^all; on E^rep the V0 models are far worse, and so are the untrained seasonal naives, so much of that gap comes from the inputs each version gives at forecast time — *solid* (counts, selections); *provisional* (scores: one year, the selection year, not out-of-sample)
- **Source:** `results/nb4_forecast/dev/` (`tools/nb4_dev_run.py`, 144 units, finished 2026-12-07;
  `tools/nb4_dev_report.py`); all tables in `results/nb4_forecast/dev/tables.md`; numbers in `docs/results_summary.md`
  ("NB4 — development fold"). Rows follow D48. Report checks: all 6 true (`no_test_year_used` among them). No test
  year was used.
- **Selections:** the same configuration in V0, V1 and V2 for 7 of 16 LightGBM groups and 6 of 16 Ridge groups
  (variable × level × horizon). Ridge picked an edge of its α grid in 20 of 48 units (11 at α = 1,000, 9 at α =
  0.001). 46 of 144 LightGBM refits stopped at the 3,000-round cap: all 18 Electricity and all 18 Cooling building
  refits, 9 Heat building refits and 1 Electricity aggregate refit.
- **Model ranking (headline, E^all and E^meas):** LightGBM has the lowest median in all 48 building rows (4 variables
  × 2 horizons × 2 sets × 3 versions). Aggregates (V0, V2): Ridge is lowest in 7 of 8 Electricity rows; LightGBM is
  lowest in every Cooling, Heat and PV row.
- **Versions, E^meas and E^all (buildings, median, V1 − V0 and V2 − V0):** LightGBM: Electricity −0.0039 to +0.0012,
  Cooling +0.0041 to +0.0066, PV −0.0003 to +0.0008 (daytime nMAE), Heat +0.0014 to +0.0303; the largest s.d. of the
  median over LightGBM seeds is 0.0087 (Heat). The untrained seasonal naives differ too in Heat (daily +0.047 to
  +0.051, weekly +0.047 to +0.103): their forecasts are the version's own earlier values, so these gaps come from the
  inputs, not from training.
- **Series means, Electricity E^meas:** the V1 and V2 means are above V0's (LightGBM day-ahead 0.626, 0.672, 0.675)
  while the medians are not; BN139, the building of F33, carries it (LightGBM day-ahead MASE 0.78 in V0, 7.38 in V1,
  7.44 in V2; daily seasonal naive 1.00, 19.71, 19.71).
- **E^rep (buildings; truth = the raw readings HEEW replaced):** median MASE of the V0 models 16.8–22.5 in
  Electricity, Cooling and Heat, against 5.7–19.6 for V1 and V2. The daily seasonal naive, which is not trained, shows
  a gap of the same kind (V0 → V1: Electricity 22.48 → 19.56, Cooling 18.36 → 12.23, Heat 18.14 → 11.09; PV daytime
  nMAE 0.294 → 0.087). In V0 the hours before a replaced reading hold HEEW's replacements; in V1 and V2 they hold raw
  readings, which are close to the raw truth. So the E^rep gap measures the version as a user sees it (training and
  inputs, `forecast.version_series`), not training alone. Few series: Electricity 7, Cooling 11, Heat 13, PV 3.
- **E^del-cell:** no cell in the 2017 universe for any variable (`edel_split_counts.csv`); no score.
- **E^del-col, coverage first:** V0 has no series for the EX columns: Cooling 11 buildings, 96,360 cells (all raw 0);
  Heat 19 buildings, 166,426 cells, 21,683 with a positive raw reading in 9 buildings. **Accuracy second (V1, V2;
  cells with a positive raw reading):** Cooling "no positive cells". Heat, 9 series, 21,683 cells: median MASE
  0.92–2.81; V1 and V2 within 0.02 of each other. The means (4.26–8.55) are set by BN088 (MASE 24.6–54.8); without it
  the mean falls to the leave-one-out minimum (1.46–2.77).
- **Runtime (wall time, local CPU, 8 threads, LightGBM 4.6.0):** LightGBM 20.54 h recorded, 14.58 h without one
  configuration that took 5.97 h more than in the other versions (its wall time spans a 5.1 h Windows standby;
  `runtime_outliers.csv`); Ridge 0.61 h; seasonal naive 13 s.
- **Open points for the author (not changed):** (a) the round cap: every Electricity and Cooling building refit
  reached 3,000 rounds; (b) the Ridge α grid: 20 of 48 selections at an edge; (c) guide §12 calls the V0 vs V1/V2
  comparison "Effect of training on V0", but the inputs change with the version too (E^rep, Heat): keep the
  user's-view comparison and name it so, or separate the two (e.g. the gap of each model minus the gap of the seasonal
  naive, or a run with V0-trained models on V1 inputs); (d) BN088 sets the Heat E^del-col mean.
- **Update (F38, 2026-12-12):** with N-HiTS and PatchTST joined (Electricity and Cooling only, budget-capped),
  LightGBM has the lowest median in 42 of the 48 building rows of E^meas and E^all; N-HiTS is lowest in the 6 Cooling
  h = 1 rows, by 0.0003–0.0047.
- **Update (2026-12-12, D52; F39):** the Ridge rows above use the D38 grid (1e-3 … 1e3). With the D52 grid (1e-5 … 1e5) Ridge is at an edge in 8 of 48 units (all at 1e-5, where the search score is flat), its headline medians moved by at most 13.2 % (building E^meas by at most 0.008), and the lowest model is unchanged in every headline row; current numbers in `results_summary.md`. Ridge development runtime: 1.14 h (rerun alongside the D51 fold run).

### F37 — N-HiTS and PatchTST on a Colab T4 (D45 timing check): a fit takes 1–12 min at 1,000 steps; NB4's deep-model grid projects to 48.3 GPU-hours for the development fold and 36.4 for the test folds, PatchTST 73 % of it; both models learn, and the validation loss is still falling at 1,000 steps in 6 of 8 runs — *solid* (measured times, one session, one GPU); *provisional* (projection: two points per model × horizon, one configuration, fixed steps; scores: seed 0, no search, the selection year)
- **Source:** `results/nb4_forecast/deep_timing/` (8 run JSONs, `summary.json`, `timing_fits.csv`, `projection.csv`,
  `projection.json`); `notebooks/NB4_deep_timing.ipynb` run by the author on 2026-12-07 (Tesla T4; Python 3.13.16,
  torch 2.14.1+cu130, neuralforecast 3.0.2, ray 2.45.0); `tools/nb4_deep_pull.py` (bundle hash and GPU checked).
  Numbers in `docs/results_summary.md` ("NB4 — N-HiTS and PatchTST timing check"). Electricity buildings, V0,
  train 2014–2016, validation and prediction on 2017; no test year in the bundle.
- **Times (fit on 42 / 139 buildings):** N-HiTS h = 1 112.4 / 221.9 s, day-ahead 60.7 / 85.8 s; PatchTST h = 1
  332.5 / 743.2 s, day-ahead 142.5 / 160.5 s. Prediction of 2017: at most 57.2 s (PatchTST h = 1, 139). The 8 runs
  took 1,954.5 s. The per-series part (b, the validation passes) is largest at h = 1: N-HiTS 1.13 s, PatchTST 4.23 s
  per series.
- **Projection (one T4):** development fold 48.32 h (N-HiTS 12.98, PatchTST 35.33), test folds 36.44 h (N-HiTS 10.06,
  PatchTST 26.38). PatchTST h = 1 alone is 23.63 h + 15.06 h. Aggregates cost almost as much as buildings (8.99 h of
  development per variable against 13.81–16.52 h): with few series the per-fit cost a dominates.
- **Learning (sanity, 139 buildings, 2017 E^meas MASE median):** N-HiTS 0.443 (h = 1), 0.780 (day-ahead); PatchTST
  0.401, 0.673; daily seasonal naive 0.946. The validation loss was lowest at the last check in 6 of 8 runs; the two
  others peaked at step 700 (PatchTST day-ahead, 139) and 900 (PatchTST h = 1, 42).
- **Implementation found on the way (research log, 2026-12-07):** Colab's Python 3.13 needs ray ≥ 2.45.0; Colab's torch
  2.14.1 is above neuralforecast 3.0.2's pin (≤ 2.6.0, installed without its pins) and ran without error; the
  library's window code needed 17.7 GiB on the T4 for N-HiTS h = 1, so windows are built on demand (same fits).
- **Open points for the author (not changed):** (a) whether the deep models run in NB4, and their scope, at about 85
  GPU-hours (for example fewer search configurations, or PatchTST on day-ahead only); (b) the step budget (D45 e):
  in 6 of 8 runs the validation loss was still falling at 1,000 steps; more steps raise the training part of a
  about in proportion; (c) the projection rests on one configuration per model; other configurations of the search
  cost more or less.
- **Update (D49, 2026-12-07):** the author decided the scope (N-HiTS both horizons, PatchTST day-ahead only;
  aggregates reuse the building configuration; 1,000 steps). Re-projection: 37.51 GPU-hours (development 16.13, test
  folds 21.38), above D49's 35; 32.37 with 10 configurations. Over the last 100 steps the validation loss fell in 7
  of the 8 timing fits (`timing_budget.csv`).

### F38 — NB4 development fold, deep models (budget-capped; 2017 = the selection year): LightGBM keeps the lowest building median in 21 of 24 E^meas rows and 21 of 24 E^all rows (9 of the 12 Electricity and Cooling rows of each; Heat and PV have no deep model); N-HiTS is lowest in the 3 Cooling h = 1 rows by less than 0.005, and in every aggregate h = 1 row of scope V0V2; Ridge stays lowest for Electricity aggregates day-ahead; most deep fits were still improving at 1,000 steps — *solid* (counts, checks, budget statistics); *provisional* (scores: one year, the selection year, not out-of-sample; budget-capped; one search draw)
- **Source:** `results/nb4_forecast/dev/` (`tools/nb4_dev_report.py`, 2026-12-12; `scores.csv`, `lowest_median.csv`,
  `deep_budget.csv`, `selected.csv`, `tables.md`); the 540 Colab units of `results/nb4_forecast/dev_deep/` (D49,
  D50); numbers in `docs/results_summary.md` ("NB4 — deep models on the development fold"). Report checks all true:
  the deep refits have the same series as the CPU units, the deep rows are scored on the same series and cells as
  LightGBM's, no test year was used. The CPU rows are unchanged by the join.
- **Run:** 540 of 540 units, 15.82 GPU-hours on Colab T4s (D49 projection 16.13), 5 sessions, 2026-12-08 to
  2026-12-12; all fits 1,000 steps with the best check's weights restored (D50).
- **Buildings (E^meas and E^all, medians, scope V0V1V2):** LightGBM is lowest in Electricity (both horizons) and in
  Cooling day-ahead in every version. Day-ahead margins to the next model are wide: Electricity 0.083–0.087 (PatchTST
  second), Cooling 0.051–0.081 (N-HiTS second). In Cooling h = 1, N-HiTS is lowest in all 3 versions and both sets
  (0.2775–0.2885 against LightGBM's 0.2790–0.2891), by 0.0003–0.0047, while the s.d. of the median over seeds is
  0.0008–0.0041 for either model: a tie at this precision. In Electricity h = 1, N-HiTS is 0.0075–0.0128 above
  LightGBM. PatchTST is below N-HiTS for Electricity day-ahead (0.671–0.673 against 0.693–0.702, E^meas) and above it
  for Cooling day-ahead (0.577–0.586 against 0.544–0.572).
- **Aggregates (scope V0V2, 5 series; E^meas and E^all):** N-HiTS is lowest in all 8 h = 1 rows (Electricity
  0.309–0.328 against Ridge's and LightGBM's 0.379–0.405; Cooling 0.252–0.264 against LightGBM's 0.269–0.271). Day-ahead:
  Ridge is lowest in the 4 Electricity rows, LightGBM in the 4 Cooling rows; PatchTST is second in 4 of these 8 rows (all V2).
  Scope V0V1V2 (3 series): `lowest_median.csv`. The deep aggregates had no search of their own (D49 item 2).
- **Versions (buildings, medians, V1 − V0 and V2 − V0, E^meas and E^all):** N-HiTS Cooling day-ahead +0.025 to +0.033
  (s.d. of the median over seeds ≤ 0.0104), against +0.004 to +0.007 for LightGBM (F36); the other deep rows −0.010
  to +0.012. The selected N-HiTS configuration is the same in the three versions there (configuration 9), so the gap is
  not a selection change.
- **E^rep (buildings; truth = the raw readings HEEW replaced; 7 and 11 series):** the deep models repeat F36's
  pattern: the V0 models are far worse (N-HiTS Cooling h = 1: 18.21 in V0 against 5.56 and 5.40 in V1 and V2;
  Electricity day-ahead 20.77 against 14.75 and 12.63). The lowest model varies across rows (Ridge 9 of 24, N-HiTS 5,
  LightGBM 4, the seasonal naives 6).
- **Budget (D49 item 3):** 374 of 540 fits still improving at the last check (N-HiTS 277 of 360, PatchTST 97 of 180);
  309 of 540 restored the step-1,000 weights (N-HiTS 254, PatchTST 55). The deep scores are therefore those of a
  1,000-step budget, not of converged models.
- **Selections:** N-HiTS picked the same configuration in V0, V1 and V2 in 2 of 4 groups; PatchTST picked
  configuration 0 (the timing check's configuration) in all 6 groups, 0.011–0.036 below the second-best search
  score.
- **Open points for the author (not changed):** (a) the budget: with most fits still improving, the deep rows may
  understate what the models reach; the label "budget-capped" is in every table; (b) the Cooling h = 1 building rows
  are a tie between N-HiTS and LightGBM at the seed precision; (c) N-HiTS Cooling day-ahead has a larger V1/V2 − V0 gap
  than LightGBM; (d) PatchTST's selection was configuration 0 everywhere; (e) no test fold has been run for any model
  (D08).
- **Update (2026-12-12, D52, D54; F39):** the Ridge numbers here are unchanged in the rows cited or moved within the quoted ranges (aggregate h = 1 Ridge and LightGBM 0.3795–0.4052); the lowest model is unchanged in every row. Under D54, the Cooling h = 1 building rows are "tied" (Holm-adjusted p 0.43–0.92) and the aggregate rows "not tested"; open point (b) is settled as a tie.

- **Update (F41, D55):** at 3,000 steps N-HiTS is below LightGBM for Electricity buildings h = 1 (selection year);
  Cooling day-ahead gaps shrink by 22–37 % and stay positive; 10 of 18 fits still improving.
### F39 — NB4 development fold: with the widened Ridge grid (D52), 8 of 48 Ridge selections are at an edge, all at the flat lower end; under D54, LightGBM is "lowest" in 42 building rows and every other tested row is "tied", Cooling h = 1 included — *solid* (counts, checks); *provisional* (scores: one year, the selection year, not out-of-sample)
- **Source:** `results/nb4_forecast/dev/` regenerated 2026-12-12 (`tools/nb4_dev_report.py`; `selected.csv`,
  `scores.csv`, `lowest_median.csv`, `lowest_test.csv`); Ridge `runs/ridge_*.json` (D52 rerun); numbers in
  `docs/results_summary.md` ("Ridge α grid widened (D52) and "lowest" or "tied" (D54)").
- **Check:** the scoring refactor (`src/nb4_scoring.py`) gives the same outputs as the previous report code on the same
  inputs (exact frame equality for 8 tables).
- **Ridge grid (D52):** at an edge in 8 of 48 units (D38 grid: 20 of 48), all at α = 1e-5 and all h = 1 (Cooling,
  Heat, PV aggregates; PV buildings). There the search score at 1e-5 and at the next grid value differs by < 5e-9
  (relative): the penalty no longer acts, so these edges are a plateau, not a missed optimum. No unit is at the upper
  edge (the 11 at α = 1,000 before now select 784.8 or 29,763.5). The selected α changed in 39 of 48 units (by more than
  0.01 in 30). Ridge medians moved by at most 13.2 %, and by more than 0.01 in 22 of 192 scored headline rows (17
  aggregate rows, mostly Heat day-ahead, at most 0.086; 5 building E^rep rows, ≤ 0.6 %); building E^meas and E^all by
  at most 0.0075. The lowest model is unchanged in all 192 headline rows. The 8 lower-edge units point to h = 1 Ridge needing no shrinkage on
  those series, rather than to a grid that is too narrow.
- **Lowest or tied (D54):** buildings, E^meas and E^all: LightGBM "lowest" in 21 of 24 rows each; the other 3 (Cooling
  h = 1, N-HiTS against LightGBM, 83 series) are "tied" (Holm-adjusted p 0.43–0.92). E^rep buildings (7–13 series):
  "tied" in all 18 tested rows. Aggregates (≤ 5 series) and PV E^rep (3 series): "not tested". No row has a deep model
  or Ridge as "lowest".
- **Choices for the author's review (D54 implementation):** two-sided test; "next" = the second-lowest median; family =
  one table of one fold; a row whose lowest-median model has a positive median paired difference is "tied" (happens in
  E^rep rows).
- **Not done:** Ridge test folds (wait for the author, D52); deep budget check (D55, the author's Colab run).

### F40 — Version effect on the development fold (D53, D56; selection year): for the seasonal naives it is the input effect (training effect 0 in buildings, at most 0.008 in V1 aggregates); for Ridge on E^rep the input effect is 78–97 % of it (symmetric headline), and on E^meas and E^all all parts are small — *solid* (decomposition by construction, reproduction checks); *provisional* (one year, the selection year; LightGBM pending; deep models on the test folds only)
- **Source:** `results/nb4_forecast/version_effect/dev/` (`tools/nb4_version_effect.py`, rerun 2026-12-12 with D56);
  numbers in `docs/results_summary.md` ("NB4 — version effect = training + input effect, development fold").
- **Method:** swapped inputs through the saved pipeline of the training version (no refit); S(A, A) reproduces every
  saved prediction exactly (180 of 180). Headline (D56): symmetric training and input effects (averages of the two
  orders), which sum to the total (|difference| ≤ 1.4e-17); the one-order versions and the interaction are reported
  too.
- **Seasonal naives:** with V0 inputs the training effect is exactly 0 in all 192 rows (their only fitted part, the
  fallback mean, is never used with V0 inputs). With V1 inputs it is non-zero in 18 V1 aggregate rows (the V1
  aggregate inputs have gaps, so the fallback mean of the training version is used), at most 0.016; the symmetric
  training effect is at most 0.008 there and exactly 0 in every building row and every V2 row. The author's
  expectation ("input effect only") holds for buildings and V2, and nearly for V1 aggregates. F36's large naive E^rep
  gap is the input effect.
- **Ridge (Electricity, Cooling, Heat buildings):** E^rep version effect −6.6 to −11.3; symmetric input effect −5.4 to
  −10.0 (78–97 % of the total), symmetric training effect −0.2 to −2.2. The two orders disagree most where the
  interaction is large (Electricity h = 1: training −0.44 with V0 inputs, −4.02 with V1 inputs; interaction −3.60). On
  E^meas and E^all all parts are within ±0.03. PV E^rep (3 series): day-ahead split about evenly; h = 1 mostly input.
- **Reading:** for these two models, what F36 called the "effect of training" on E^rep is mainly what the model is fed
  at forecast time.
- **Pending:** LightGBM (12 of 16 units wait for the D51 run's development-fold boosters; the 4 Heat and PV aggregate
  units are done); N-HiTS and PatchTST on the test folds only (D56).

### F41 — Deep budget check (D55; development fold, selection year): at 3,000 steps the N-HiTS medians fall by 4–10 %, Cooling day-ahead's V1 − V0 and V2 − V0 gaps shrink by 22–37 % but stay positive, Electricity h = 1's stay within ±0.006, N-HiTS drops below LightGBM for Electricity h = 1, and 10 of 18 fits are still improving; GPU time × 3.0 — *solid* (checks, counts, GPU time); *provisional* (one year, the selection year; two groups; three seeds; one model)
- **Source:** `results/nb4_forecast/deep_budget/` (`tools/nb4_deep_budget_pull.py`, 2026-12-12; Colab T4); numbers in
  `docs/results_summary.md` ("NB4 — D55 deep budget check").
- **Design:** N-HiTS, Cooling buildings day-ahead and Electricity buildings h = 1, V0–V2, seeds 0–2, each group's
  selected configuration, 3,000 against 1,000 steps (the development loop's refits). The two arms also differ in the
  learning-rate schedule (halved every max_steps // 3 steps; D55 c).
- **Scores:** Cooling medians −0.047 to −0.060, Electricity −0.016 to −0.023. Cooling gaps: E^meas V1 − V0 +0.026 →
  +0.017, V2 − V0 +0.024 → +0.019; E^all +0.033 → +0.021 and +0.029 → +0.020 (seed s.d. of the medians 0.005–0.009).
  Electricity gaps −0.004 to +0.006 at both budgets (E^all V1 − V0 −0.000 → +0.006; seed s.d. ≤ 0.0025).
- **Against LightGBM** (same year and scope; both stopped on 2017): Cooling day-ahead LightGBM stays lower in all 6
  rows (by 0.005–0.022 at 3,000 steps, 0.052–0.082 at 1,000); Electricity h = 1 N-HiTS becomes lower in all 6 rows
  (by 0.006–0.013; at 1,000 steps it was higher by 0.006–0.013). F38's "LightGBM lowest" for Electricity buildings
  h = 1 depends on the 1,000-step budget.
- **Budget:** still improving at the last check 16 of 18 fits at 1,000 steps, 10 of 18 at 3,000; best check at the
  last check 16 and 8; restored step median 2,900 (min 2,200). GPU time 0.94 → 2.82 h (× 2.99).
- **Reading:** a longer budget lowers every N-HiTS median and reduces, without removing, the Cooling day-ahead
  version gaps that F38 reported; 3,000 steps is still not converged for about half the fits. The step count of the deep test folds is
  the author's decision (D55; D58 projection 8.91 GPU-h at 1,000 steps, 16.56 with N-HiTS at 3,000).
