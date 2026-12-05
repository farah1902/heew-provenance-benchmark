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
