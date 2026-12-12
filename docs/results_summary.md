# Results summary

The only source of numbers the paper may cite. Every number gives its source file. Update it whenever a number
changes.

---

## P0 audit (HEEW, archive SHA-256 `6e206eec…2726`)

Source: `docs/HEEW_audit.md` (reference copy, 2026-12-01). The ported scripts (`src/audit/`) write the same
numbers to `results/audit/out/*.json`; reproduction verified 2026-12-04 (`results/audit/repro_check.json`, F11).

| Quantity | Value | Source (audit §) |
|---|---|---|
| Archive | `HEEW-20250912.zip`, 244,469,660 bytes, SHA-256 `6e206eec75566888b80e29cb254fd3214ac16b8675099c2f493a2dcab9032726` | header |
| Files per folder | 153 (152 energy + 1 weather), 78,888 hourly rows each | §1, §2 |
| Filled-in building cells (codes 1+2+3) | 205,125: E 49,932; PV 16,228; C 81,068; H 57,897 | §5.1 |
| Replaced raw readings (code 3) | 129,018: E 15,098; PV 15,143; C 44,087; H 54,690 | §5.1 |
| Positive readings deleted to −1 (code 4) | Cooling 142,974 (17 BN); Heat 151,738 (25 BN); 44 columns, 37 with raw Q75 = 0 | §5.2 |
| Region electricity filled share (energy) | 0.68% | §5.4 |
| CN04 PV filled share (energy) | 36.7% | §5.4 |
| Zero runs ≥ 24 h in active Electricity | 583 runs, 284,760 h, 102 BN | §3.4 |
| Buildings / measured region totals (pooled) | PV 37.9%, cooling 88.7%, heat 82.3%, electricity 99.7% | §6.4 |
| Re-run of authors' code vs published | 0 differing cells (152 energy files × 6 columns; weather file) | §5.8 |
| Fingerprint detection vs exact mask | precision 0.08–0.53, recall 0.42–0.56 | §5.7 |

---

## P4 / NB1 — provenance (archive SHA-256 `6e206eec…2726`)

Source: `results/nb1_provenance/` (NB1, 2026-12-05). The gate passed: every check in `summary.json` is true.

### Gate checks against the audit

| Check | Result |
|---|---|
| Codes 0–6 vs the audit mask | 0 differing cells |
| §5.1 counts | 28/28 equal |
| Cleaning re-implementation (`src/tcca.py`) vs published building values | 0 differing cells (E, PV, C, H) |
| Z runs (audit §3.4) | equal per variable |
| φ energy shares and hours with φ > 50 % (§5.4) | equal |
| Weather filled cells (§5.6) | equal (1,309) |
| Deleted cells, positive readings and files (§5.2) | equal |

### Synthetic cells and random draws

| Quantity | Value | Source |
|---|---|---|
| Filled cells drawn at random (no ±1/24/168/720 h pair) | E 23,915 / 49,932 (47.9 %); PV 5,983 / 16,228 (36.9 %); C 30,001 / 81,068 (37.0 %); H 21,069 / 57,897 (36.4 %) | `tcca_mechanisms.csv` |
| Fill method in K1 (2,171 filled cells) | ±1 h 146; ±24 h 2,012; random 13 | `episodes.csv` |
| BN144 PV replaced (K3) | 14,135 h; θ = 5.20 kW; raw max 665.1 kW; 95.1 % of BN144 raw PV energy replaced; 5,913 by random draw | `episodes.csv`, `tcca_columns.csv` |

### Deleted readings and interior −1

| Quantity | Value | Source |
|---|---|---|
| Deleted positive readings by θ = 0 + zero-column rule | Cooling 137,341 of 142,974 (11 of 17 columns); Heat 151,738 of 151,738 (20 of 20 columns) | `tcca_mechanisms.csv`, `deleted_columns.csv` |
| Deleted positive readings by a random draw of −1 | Cooling 5,633; Electricity 31 | `tcca_mechanisms.csv` |
| Interior −1 in Electricity (K6) | 777 cells (BN018, BN048, BN053, BN142; BN053 744), all from random draws of −1 | `episodes.csv` |
| K4 columns | BN106 10,012 h (max 525.6 Ton); BN037 10,344 h (max 1,307.4 Ton); BN082 10,344 h (max 155.1 Ton); θ = 0 for all three | `episodes.csv` |
| K4 check, CN03 raw total (22,028 h) | published members 78.1 %; with deleted readings 80.4 %; r = 0.21 | `summary.json` → `k4_check` |

### Episodes

| Quantity | Value | Source |
|---|---|---|
| K1 window | 2021-05-18 19:00 to 05-19 09:00, 15 h at φ = 100 %. All 147 BN raw-empty in 14 h. At 09:00: 126 empty, 2 coded, 19 zeros kept. At 18:00: valid raw sum 5,353 kW vs 22,178 kW at 17:00 | `episodes.csv` |
| K2 hours (φ > 0.5) | 2016-03-23 16:00 (99.9 %); 2016-05-23 02:00 (76.9 %); 2021-04-21 08:00 and 09:00 (100 %) | `episodes.csv` |
| K5 (BN110–113 Electricity Z run) | 23,289 h from 2019-08-01 04:00; raw: 93,088 zeros, 68 empty of 93,156 | `episodes.csv` |
| K7 impossible weather hours | 17 (15 with T = Td = RH = 0; 3 with pressure 0); 17/17 already in the raw file | `episodes.csv` |
| K8 raw building sum / raw region total, Electricity | 2014 87.7 %; 2015 96.6 %; 2016 97.0 %; 2017 97.8 %; 2018 100.4 %; 2019 100.7 %; 2020 103.1 %; 2021 104.7 %; 2022 112.1 % | `episodes.csv` |

### Typology counts

| Quantity | Value | Source |
|---|---|---|
| Z cells on building files | E 284,760; PV 110,535; C 521,602; H 885,616 | `tab2_typology.csv` |
| A: aggregate-hours with φ > 0 (Total + 4 CN) | E 66,005; PV 15,017; C 103,137; H 47,736 | `tab2_typology.csv` |

---

## NB2 part 1 — campus-wide gaps, flag B, drop check (D15)

Source: `results/nb2_versions/` (NB2 part 1, 2026-12-05). All 3 checks in `summary_part1.json` are true.

| Quantity | Value | Source |
|---|---|---|
| Campus-wide gap hours G (≥ 50 % of active BN raw-missing, Electricity) | 19 h in 4 episodes | `gap_episodes.csv` |
| Episodes | G1 2016-03-23 16:00 (1 h); G2 2016-05-23 02:00 (1 h); G3 2021-04-21 08:00–09:00 (2 h); G4 2021-05-18 19:00 – 05-19 09:00 (15 h) | `gap_episodes.csv` |
| Boundary hours B | 8 (2 per episode) | `gap_boundary_hours.csv` |
| Same counts with other definitions of "active" (published not placeholder; all 147 BN) | 19 / 8 and 19 / 8 | `summary_part1.json` |
| G hours = audit hours with region φ > 50 % | yes (19/19) | `summary_part1.json` |
| Drop check: hours with > 50 % drop vs one week earlier, G = 0 | 32 h on 24 days; 2 are B | `drop_check.csv` |
| Largest drops | 2017-04-09 12:00 −93.6 %; 2021-04-21 10:00 −91.4 % (B); 2022-02-09 06:00 −88.7 % | `drop_check.csv` |

---

## NB2 part 2 — flag C, data versions V0–V3 (D15, D17–D23, D28)

Source: `results/nb2_versions/` (NB2 re-run after D47, 2026-12-06). All 91 checks in `summary.json` are true; 72 unit
tests pass (`unit_tests.txt`). Rebuild from the archive: 102 of 102 arrays identical (`rebuild_check.json`). D47
changed V1–V3 (code 4 cells keep their raw reading); V0, the flags and the truth set did not change (see the D47
section below). Numbers from earlier runs are in git history, F23, F24 and F28.

| Quantity | Value | Source |
|---|---|---|
| Campus-dip hours C (Eq. 3c, D19: not at G hours) | 17 h (the D17 rule without the G exclusion gives 23 h, 6 of them G hours) | `c_hours.csv`, `summary.json` |
| C hours: share of active buildings dipping > 50 % vs a week earlier | 39.7–95.8 % (median 90.6 %) | `c_hours.csv` |
| Truth cells at G hours (removed by D19) | E 77; PV 26; C 44; H 11 (all in the 6 G hours that were C hours before D19) | `versions_counts_buildings.csv` (`truth_removed_by_G`) |
| Truth cells M = 1 (same in V0, V1, V2; unchanged by D19) | E 10,793,710; PV 3,489,761; C 6,817,722; H 3,429,639 | `versions_counts_buildings.csv` |
| Truth cells with a value in V3 (C-BDG2, D23, D28) | E 10,755,130; PV 3,426,091; C 6,792,676; H 3,406,746 | `versions_counts_buildings.csv` |
| Building cells flagged G / B / C (installed cells, V1–V3) | E 2,758 / 1,136 / 2,388; PV 874 / 368 / 782; C 1,924 / 788 / 1,655; H 1,326 / 552 / 1,173 | `versions_counts_buildings.csv` |
| EX members (D20) | C 11; H 25; E 0; PV 0 (names in `ex_members.csv`) | `ex_members.csv` |
| V1 aggregate hours missing, Total / CN01 / CN02 / CN03 / CN04 (after D47) | E 63,652 / 14,557 / 33,029 / 55,593 / 27,598; PV 59,582 / 464 / 7,747 / 41,487 / 27,898; C 26,169 / 177 / 13,486 / 19,776 / 679; H 2,294 / 43 / 45 / 2,294 / 0 (H CN04 not installed in every hour) | `versions_counts_aggregates.csv` |
| V2 aggregate hours missing | 39 or 40 for every variable and aggregate (H CN04 not installed in every hour) | `versions_counts_aggregates.csv` |
| V2 aggregate hours with completeness < 1 (Total; after D47) | E 23,077; PV 66; C 26,130; H 2,260 | `versions_counts_aggregates.csv` |
| V3 aggregate hours missing, Total / CN01 / CN02 / CN03 / CN04 (D23, D28; after D47) | E 68,036 / 15,150 / 38,456 / 59,992 / 31,686; PV 62,627 / 2,009 / 8,687 / 46,169 / 29,449; C 40,398 / 180 / 19,577 / 31,201 / 7,651; H 22,752 / 150 / 1,622 / 22,244 / 0 | `versions_counts_aggregates.csv` |
| Same 50 % rule on V3, cells (variable × aggregate × fold) that differ from V1 (after D47) | 9 of 120: E CN02 dev, E CN03 2018, PV CN03 2022, C CN02 dev, C CN03 2018 and 2019, C Total 2020, 2021 and 2022 (all pass in V1, fail in V3). With D47, C CN03 2020 passes in V3 and C Total 2020 passes in V1 | `v3_aggregate_folds.csv`, `v1_aggregate_folds.csv` |
| Aggregate truth hours (Magg), Total / CN01 / CN02 / CN03 / CN04 | E 12,856 / 64,329 / 45,437 / 19,855 / 47,856; PV 13,118 / 78,424 / 70,308 / 37,261 / 37,100; C 30,154 / 78,711 / 50,464 / 45,187 / 69,026; H 45,630 / 56,462 / 78,740 / 45,684 / 0 | `versions_counts_aggregates.csv` |
| V1 fold rule (D20): aggregates that pass, dev / test 2018 / 2019 / 2020 / 2021 / 2022 (after D47) | E: CN01, CN02, CN04 in every fold, plus CN03 in test 2018; PV: CN01–CN03 (dev, 2018), CN01–CN04 (2019–2022); C: CN01, CN02, CN04 (dev), CN01–CN04 (2018, 2019), Total + CN01–CN04 (2020–2022; Total 2020 is new with D47); H: Total, CN02, CN03 (dev–2019), plus CN01 (2020–2022) | `v1_aggregate_folds.csv` |
| V1 present share, Electricity Total / PV Total, over the folds | 20.6–29.7 % / 26.7–33.2 % (never pass) | `v1_aggregate_folds.csv` |
| V2 cells filled by us (R6; after D47) | E 1,087; PV 206; C 2,785; H 309 (before D47: 1,118; 206; 4,838; 212) | `versions_counts_buildings.csv` |
| R5 cells removed (V2) | 7 (1 sentinel, 1 spike, 5 BN078 Heat cells; all 7 are code 3, none is truth) | `r5_outliers.csv` |
| V3 (C-BDG2, D23, D28) cells removed: S-H-ESD (buildings) / beyond V1 / truth cells (after D47) | E 51,606 (93) / 44,065 / 38,580; PV 70,732 (45) / 65,487 / 63,670; C 60,617 (67) / 60,617 / 25,046; H 67,709 (58) / 67,709 / 22,893 (the removals did not change; "beyond V1" grew because V1 now keeps the code 4 readings) | `v3_removals.csv` |
| V3 rounding-level columns (D28) / of them at the 2 % cap, of columns with raw values | E 0 / 0 of 146; PV 1 / 1 of 46; C 14 / 13 of 102; H 42 / 32 of 70 | `v3_removals.csv` |
| V3 cells removed in rounding-level columns (truth cells) | PV 1,577 (0); C 21,377 (1,369); H 54,517 (11,233) | `v3_removals.csv` |
| Weather missing hours per column: V1 / V2 | 187 / 106–114 (V2 fills 81–88) | `versions_counts_weather.csv` |

## C-BDG2 vs BDG2's released cleaned meters (D22, D23, D25, D28; BDG2 Zenodo v1.0)

Source: `results/cbdg2_check/` (`tools/check_cbdg2.py`, `tools/diagnose_cbdg2.py`, rerun after D28, 2026-12-05). Zip
MD5 checked. Numbers with the D24 guard (gate failed) are in F28 and git history (commit 6864053); before D23, in F25.

| Quantity | Value | Source |
|---|---|---|
| Released output | the outlier step (`_cleaned1`) for all 8 meters: zeros kept (electricity 1,115,924 zero cells), no value changed or added | `removed_cells.csv`, F25 |
| Columns excluded from the gate (left uncleaned by the release, D25) | 140 of 3,053 (all 140 differ: 17,161 extra cells) | `release_uncleaned_columns.csv`, `mismatch_summary.json` |
| D25 gate, cleaned columns (2,913): cells with a raw value that agree / release's removals found | electricity 99.997 % / 99.891 %; chilledwater 99.996 / 99.998; gas 99.994 / 99.814; hotwater 99.985 / 99.887; irrigation 99.859 / 97.266; solar 100 / 100; steam 99.999 / 99.938; water 99.986 / 99.963; all 99.994 / 99.868 (454,013 / 454,613) | `gate.csv` |
| Gate result | **passes** (every meter type and pooled) | `summary.json` |
| Rounding-level columns (D28; residual MAD 0 at the reading precision) | 337 of 3,053 (electricity 23, chilledwater 68, gas 54, hotwater 61, irrigation 33, solar 1, steam 34, water 63); 315 of them cleaned by the release | `summary.json` (`shesd_status`) |
| Rounding-level columns at the 2 % cap: ours / release (cleaned columns) | 288 of 337 / 262 of 315 | `summary.json` (`shesd_status`) |
| D28 residual, cleaned columns: columns / differing / release removals / extra cells / missed cells | rounding level 315 / 21 / 91,073 / 2,225 / 570; other 2,598 / 16 / 363,540 / 38 / 30 | `summary.json` (`residual_D28_cleaned_columns`), `gate_by_column_kind.csv` |
| Same, by kind, against the gate thresholds (information) | rounding-level columns 99.948 % agree / 99.374 % found (electricity 96.11 % and irrigation 96.95 % found are below 97 % on this subset); other columns 99.9998 % / 99.992 % | `gate_by_column_kind.csv` |
| Differing cleaned columns by cause | rounding_level 21 (all at our cap; release at cap in 16); margin 16 | `mismatch_causes.csv`, `mismatch_summary.json` |
| Numeric path (D28) | float64; closed-form periodic robust STL; numpy median/MAD; scipy 1.12.0 `t.ppf`; numpy 1.26.4 | `summary.json` (`numeric_path`) |

## Evaluation set E^rep (D30)

Source: `results/evaluation_sets/` (`tools/evaluation_sets.py`, 2026-12-05; NB2 flags and V2's R5 mask).

| Quantity | Value | Source |
|---|---|---|
| E^rep building cells (code-3 cells; removed by R5; buildings) | E 15,096 (15,098; 2; 14); PV 15,143 (15,143; 0; 3); C 44,087 (44,087; 0; 38); H 54,685 (54,690; 5; 23); all 129,011 | `erep_counts.csv` |
| E^rep aggregate hours, Total / CN01 / CN02 / CN03 / CN04 | E 2,380 / 2 / 415 / 3,447 / 3,422; PV 6,254 / 0 / 832 / 140 / 14,134; C 17,657 / 0 / 14,236 / 10,439 / 7,926; H 30,959 / 3 / 103 / 30,905 / 0 | `erep_counts.csv` |
| E^rep cells at G/B/C hours / in Z (kept, information) | E 1 / 12; PV 1 / 244; C 3 / 153; H 2 / 2,183 | `erep_counts.csv` |
| E^rep building cells per year 2014 … 2022 | `erep_by_year.csv` | `erep_by_year.csv` |

## Mostly-zero columns: scale collapse in both cleanings (F29)

Source: `results/mostly_zero/` (`tools/mostly_zero_columns.py`, 2026-12-05; HEEW V3 after D28; BDG2 Zenodo v1.0).

| Quantity | Value | Source |
|---|---|---|
| HEEW columns with TCCA θ = 0 and positive readings (positive readings) | E 0; PV 0; C 13 (138,426); H 20 (151,738) | `summary.json`, `columns.csv` |
| HEEW near-constant columns for S-H-ESD (residual MAD 0 at reading precision) / at the 2 % cap (of columns with raw values) | E 0 / 0 of 146; PV 1 / 1 of 46; C 14 / 13 of 102; H 42 / 32 of 70 | `summary.json` |
| HEEW θ = 0 columns that are also near-constant for S-H-ESD | C 13 of 13; H 25 of 25 | `summary.json` |
| C-BDG2 removals in HEEW rounding-level columns: cells / among the column's highest values / zeros | PV 1,577 / 1,577 / 0; C 21,377 / 21,377 / 2,925 (BN055, BN110: 99.999 % and 99.97 % zeros); H 54,517 / 54,517 / 0 | `summary.json`, `columns.csv` |
| BDG2 release, rounding-level columns: columns / cleaned / at the cap / removals / zeros / among the highest values | 337 / 315 / 262 / 91,073 / 0 / 90,594 (99.5 %) | `summary.json` (`bdg2_rounding_level_total`), `bdg2_columns.csv` |

## NB3 — injection smoke test, development seed 100 (D27, D29) — superseded by the development-seed section below

Source: `results/nb3_injection/smoke_*.csv` at commit 2add930 (NB3 run 2026-12-05; 50 checks true; runtime 30 min; the files were replaced by `dev_*.csv`, whose seed-100 rows reproduce them exactly). Seeds run: [100]; test seeds run: none. Injection years 2014–2017. **One seed: provisional.**

| Quantity | Value | Source |
|---|---|---|
| Gap model per variable: solo building gaps (all interior gaps) / campus-wide episodes / p_sim | E 1,310 (1,816) / 4 / 0.0030; PV 45 (208) / 4 / 0.0816; C 3,230 (3,580) / 4 / 0.0012; H 59 (307) / 4 / 0.0635 | `gap_model.json` |
| Campus-wide episode lengths (h), every variable | 1 1 2 15 | `gap_model.json` |
| Solo building-gap length (h): median / p90 / p99 / max | E 12 / 21.1 / 159.9 / 6,256; PV 1 / 20.6 / 25.0 / 25; C 5 / 13.0 / 58.0 / 3,915; H 1 / 13.0 / 941.9 / 2,208 | `gap_model.json`, `gap_lengths.csv` |
| Solo building gaps by length 1 / 2–3 / 4–24 / > 24 h (share of gaps) | E 21.8 % / 9.8 % / 61.5 % / 6.8 %; PV 60.0 % / 17.8 % / 11.1 % / 11.1 %; C 23.7 % / 20.7 % / 50.5 % / 5.0 %; H 62.7 % / 20.3 % / 10.2 % / 6.8 % | `gap_model.json` |
| Eligible cells 2014–2017 (CN01–CN04) | E 2,603,012; PV 1,179,740; C 1,538,388; H 1,103,588 (H CN04 has no Magg hour) | `source_stretches.csv` |
| Injected cells at 0.5 % (realised rate; events, of them simultaneous; redraws) | E 14,971 (0.575 %; 838, 1; 19); PV 6,301 (0.534 %; 301, 80; 704); C 7,762 (0.505 %; 917, 4; 397); H 6,787 (0.615 %; 195, 40; 388) | `smoke_injection.csv` |
| Injected cells at 2 % (realised rate; events, of them simultaneous; redraws) | E 52,084 (2.001 %; 2,396, 4; 65); PV 23,612 (2.001 %; 905, 296; 2,534); C 30,799 (2.002 %; 3,582, 9; 1,780); H 22,406 (2.030 %; 571, 150; 1,860) | `smoke_injection.csv` |
| Injected cells at 8 % (realised rate; events, of them simultaneous; redraws) | E 208,264 (8.001 %; 12,533, 33; 437); PV 94,402 (8.002 %; 3,335, 1,108; 10,250); C 123,110 (8.003 %; 15,010, 32; 7,896); H 88,634 (8.031 %; 3,471, 765; 8,740) | `smoke_injection.csv` |
| Gaps at 0.5 % by length 1 / 2–3 / 4–24 / > 24 h | E 179 / 104 / 508 / 55; PV 790 / 648 / 252 / 19; C 341 / 188 / 458 / 50; H 522 / 161 / 240 / 9 | `smoke_gap_lengths.csv` |
| Gaps at 2 % by length 1 / 2–3 / 4–24 / > 24 h | E 514 / 334 / 1,582 / 168; PV 2,250 / 1,437 / 1,145 / 57; C 1,011 / 771 / 1,840 / 197; H 1,235 / 610 / 418 / 29 | `smoke_gap_lengths.csv` |
| Gaps at 8 % by length 1 / 2–3 / 4–24 / > 24 h | E 3,604 / 1,901 / 8,147 / 775; PV 8,388 / 4,960 / 4,702 / 230; C 4,305 / 3,083 / 7,507 / 751; H 7,302 / 4,236 / 3,168 / 165 | `smoke_gap_lengths.csv` |
| Gaps at 0.5 %: all / peak / holiday / season edge | E 846 / 360 / 26 / 305; PV 1,709 / 306 / 7 / 598; C 1,037 / 343 / 24 / 354; H 932 / 529 / 45 / 266 | `smoke_hard_case_counts.csv` |
| Gaps at 2 %: all / peak / holiday / season edge | E 2,598 / 1,189 / 74 / 941; PV 4,889 / 1,036 / 71 / 1,604; C 3,819 / 1,348 / 104 / 1,368; H 2,292 / 1,189 / 147 / 797 | `smoke_hard_case_counts.csv` |
| Gaps at 8 %: all / peak / holiday / season edge | E 14,427 / 6,079 / 530 / 5,512; PV 18,280 / 3,652 / 646 / 6,212; C 15,646 / 5,563 / 406 / 5,919; H 14,871 / 7,654 / 505 / 5,363 | `smoke_hard_case_counts.csv` |
| Tags with fewer than 200 gaps (seed 100) | E 0.5 %: holiday; E 2 %: holiday; PV 0.5 %: holiday; PV 2 %: holiday; C 0.5 %: holiday; C 2 %: holiday; H 0.5 %: holiday; H 2 %: holiday | `smoke_hard_case_counts.csv` |
| Coverage (share of injected cells filled) C-lin / C-snaive / C-HEEW, at 0.5 / 2 / 8 % | E 0.028 / 1.000 / 1.000, 0.024 / 1.000 / 0.999, 0.037 / 1.000 / 0.999; PV 0.331 / 1.000 / 1.000, 0.217 / 1.000 / 1.000, 0.195 / 1.000 / 1.000; C 0.102 / 1.000 / 1.000, 0.094 / 1.000 / 1.000, 0.097 / 1.000 / 0.998; H 0.124 / 1.000 / 1.000, 0.110 / 1.000 / 1.000, 0.178 / 1.000 / 1.000; C0 and C-BDG2 0 | `smoke_coverage.csv` |
| FE on common cells at 0.5 % (D29d), median / mean, C-lin; C-snaive; C-HEEW (cells), gaps 1 h \| 2–3 h | E 0.197 / 0.306, 0.537 / 1.010, 0.197 / 0.306 (178) \| 0.280 / 0.510, 0.594 / 0.986, 0.439 / 0.743 (238); PV 0.256 / 0.594, 0.137 / 1.955, 0.256 / 0.594 (790) \| 1.385 / 1.686, 0.331 / 1.685, 0.453 / 1.190 (1,296); C 0.134 / 0.276, 0.814 / 1.251, 0.134 / 0.280 (332) \| 0.162 / 0.373, 0.630 / 2.149, 0.255 / 0.563 (442); H 0.000 / 0.311, 0.000 / 1.082, 0.000 / 0.314 (522) \| 0.000 / 0.334, 0.000 / 0.662, 0.000 / 0.358 (322) | `smoke_fill_error.csv` |
| FE on common cells at 2 % (D29d), median / mean, C-lin; C-snaive; C-HEEW (cells), gaps 1 h \| 2–3 h | E 0.216 / 0.381, 0.549 / 0.991, 0.216 / 0.381 (513) \| 0.278 / 0.467, 0.617 / 1.092, 0.422 / 0.756 (750); PV 0.332 / 0.643, 0.071 / 1.387, 0.328 / 0.605 (2,250) \| 0.932 / 1.213, 0.096 / 1.124, 0.153 / 0.989 (2,875); C 0.114 / 0.285, 0.697 / 1.163, 0.114 / 0.282 (982) \| 0.184 / 0.392, 0.619 / 1.810, 0.272 / 0.596 (1,850); H 0.000 / 0.374, 0.000 / 1.106, 0.000 / 0.338 (1,235) \| 0.000 / 0.441, 0.155 / 1.243, 0.075 / 0.470 (1,220) | `smoke_fill_error.csv` |
| FE on common cells at 8 % (D29d), median / mean, C-lin; C-snaive; C-HEEW (cells), gaps 1 h \| 2–3 h | E 0.196 / 0.394, 0.566 / 1.055, 0.196 / 0.370 (3,603) \| 0.265 / 0.554, 0.552 / 0.975, 0.443 / 0.815 (4,172); PV 0.163 / 0.540, 0.044 / 0.986, 0.163 / 0.535 (8,388) \| 0.350 / 0.883, 0.003 / 0.815, 0.022 / 0.770 (9,976); C 0.115 / 0.321, 0.635 / 1.281, 0.115 / 0.294 (4,212) \| 0.167 / 0.368, 0.650 / 1.329, 0.274 / 0.587 (7,440); H 0.000 / 0.331, 0.000 / 1.090, 0.000 / 0.312 (7,302) \| 0.000 / 0.387, 0.000 / 1.083, 0.068 / 0.524 (8,493) | `smoke_fill_error.csv` |
| Common cells in gaps 4–24 h and > 24 h | 0 for every variable and rate (C-lin fills gaps ≤ 3 h only) | `smoke_fill_error.csv` |
| Information: FE at 8 % on cells filled by C-snaive and C-HEEW, median / mean, C-snaive; C-HEEW, gaps 4–24 h \| > 24 h | E 0.557 / 1.188, 0.458 / 0.875 \| 0.648 / 1.219, 0.815 / 1.673; PV 0.033 / 1.076, 0.025 / 0.839 \| 0.020 / 1.056, 0.013 / 0.702; C 0.644 / 1.370, 0.300 / 0.671 \| 0.652 / 1.084, 0.510 / 0.868; H 0.000 / 0.854, 0.000 / 0.470 \| 0.000 / 0.839, 0.748 / 2.720 | `smoke_fill_error.csv` |
| FE on common cells at 8 % by tag, median C-lin / C-snaive / C-HEEW (common cells) | E peak 0.464 / 0.707 / 0.625 (559), holiday 0.153 / 0.775 / 0.176 (275), season_edge 0.231 / 0.543 / 0.336 (3,760); PV peak 1.236 / 1.506 / 0.791 (944), holiday 0.000 / 0.000 / 0.000 (557), season_edge 0.174 / 0.006 / 0.041 (6,869); C peak 0.119 / 0.438 / 0.162 (1,556), holiday 0.134 / 0.553 / 0.241 (237), season_edge 0.153 / 0.644 / 0.209 (4,267); H peak 0.000 / 0.000 / 0.000 (6,979), holiday 0.000 / 0.182 / 0.118 (444), season_edge 0.000 / 0.190 / 0.038 (5,852) | `smoke_fill_error_by_tag.csv` |
| False-outlier rate 2014–2022, C-BDG2 / C-HEEW at 0.5 / 2 / 8 % (C0, C-lin, C-snaive: 0) | E 0.325 % / 0.0000 %, 0.331 % / 0.0001 %, 0.327 % / 0.0003 %; PV 1.441 % / 0.0013 %, 1.678 % / 0.0031 %, 1.747 % / 0.0088 %; C 0.361 % / 0.0006 %, 0.366 % / 0.0028 %, 0.371 % / 0.0085 %; H 0.672 % / 0.0000 %, 0.667 % / 0.0000 %, 0.645 % / 0.0000 % | `smoke_false_outliers.csv` |
| False-outlier rate 2014–2017, C-BDG2 / C-HEEW at 0.5 / 2 / 8 % (C0, C-lin, C-snaive: 0) | E 0.364 % / 0.0000 %, 0.395 % / 0.0000 %, 0.394 % / 0.0000 %; PV 2.457 % / 0.0021 %, 2.794 % / 0.0049 %, 3.024 % / 0.0144 %; C 0.411 % / 0.0007 %, 0.419 % / 0.0007 %, 0.430 % / 0.0079 %; H 0.825 % / 0.0000 %, 0.836 % / 0.0000 %, 0.855 % / 0.0000 % | `smoke_false_outliers.csv` |
| C-BDG2 at 8 %, all years: truth cells deleted (buildings) / all cells with a value removed | E 34,610 (84) / 47,325; PV 59,325 (43) / 61,892; C 24,829 (45) / 60,328; H 21,546 (28) / 65,915 | `smoke_false_outliers.csv` |
| C-HEEW at 8 %, all years: truth cells replaced / deleted; all cells with a value deleted (−1) | E 30 / 0; 37; PV 298 / 0; 0; C 561 / 7; 873,238; H 0 / 0; 1,971,691 | `smoke_false_outliers.csv` |

## NB3 — development seeds 100–104 (D29, D31–D33)

Source: `results/nb3_injection/` (NB3 run 2026-12-05; 365 checks true; runtime 76 min). Seeds run: [100, 101, 102, 103, 104]; test seeds run: none. Injection years 2014–2017. Pooled = mean ± sample s.d. over the five seeds of the per-seed value. Seed 100 reproduces the smoke run's masks (SHA-256 check). **Development seeds only.** The test seeds 0–9 are in the next section.

| Quantity | Value | Source |
|---|---|---|
| Realised injected rate at 0.5 % (mean ± s.d.; min–max over seeds) | El 0.573 % ± 0.068 % (0.518 %–0.686 %); PV 0.523 % ± 0.020 % (0.503 %–0.553 %); Co 0.511 % ± 0.019 % (0.501 %–0.544 %); He 0.647 % ± 0.133 % (0.529 %–0.838 %) | `dev_pooled_injection.csv` |
| Realised injected rate at 2 % (mean ± s.d.; min–max over seeds) | El 2.014 % ± 0.015 % (2.001 %–2.036 %); PV 2.014 % ± 0.010 % (2.001 %–2.025 %); Co 2.011 % ± 0.017 % (2.002 %–2.041 %); He 2.099 % ± 0.098 % (2.003 %–2.223 %) | `dev_pooled_injection.csv` |
| Realised injected rate at 8 % (mean ± s.d.; min–max over seeds) | El 8.001 % ± 0.000 % (8.001 %–8.002 %); PV 8.012 % ± 0.013 % (8.002 %–8.032 %); Co 8.002 % ± 0.001 % (8.001 %–8.003 %); He 8.045 % ± 0.044 % (8.007 %–8.117 %) | `dev_pooled_injection.csv` |
| Gaps pooled over seeds at 0.5 %: all / peak / holiday / season edge | E 3,797 / 1,596 / 119 / 1,272; PV 7,246 / 1,242 / 165 / 2,440; C 4,821 / 1,742 / 174 / 1,756; H 3,329 / 1,892 / 192 / 929 | `dev_holiday_decision.csv` |
| Gaps pooled over seeds at 2 %: all / peak / holiday / season edge | E 15,624 / 6,360 / 538 / 5,171; PV 26,742 / 4,549 / 676 / 8,686; C 18,613 / 6,829 / 541 / 6,867; H 12,148 / 6,662 / 554 / 4,410 | `dev_holiday_decision.csv` |
| Gaps pooled over seeds at 8 %: all / peak / holiday / season edge | E 73,942 / 30,452 / 2,394 / 26,839; PV 96,774 / 19,288 / 3,080 / 32,717; C 76,697 / 28,113 / 1,983 / 29,229; H 76,943 / 40,753 / 2,893 / 28,780 | `dev_holiday_decision.csv` |
| Holiday targeted placement (D33: pooled holiday gaps < 200) | C at 0.5 % (174 pooled); E at 0.5 % (119 pooled); H at 0.5 % (192 pooled); PV at 0.5 % (165 pooled) | `dev_holiday_decision.csv` |
| Targeted matrices: holiday gaps main + extra = pooled total (rate of the targeted matrix, min–max) | C 0.5 %: 174 + 63 = 237 (0.503 %–0.544 %); E 0.5 %: 119 + 81 = 200 (0.528 %–0.695 %); H 0.5 %: 192 + 65 = 257 (0.529 %–0.854 %); PV 0.5 %: 165 + 98 = 263 (0.503 %–0.566 %) | `dev_holiday_targeted.csv` |

**Main result A (short gaps), 8 %:** FE mean ± s.d. / FE median ± s.d. over seeds (scaled, Eq. 13); cells = mean cells per seed (`dev_pooled_fill_error.csv`).

| Variable | Cells | Bin | C-lin | C-snaive | C-HEEW | Cells per seed |
|---|---|---|---|---|---|---|
| Electricity | all | 1 | 0.416 ± 0.031 / 0.197 ± 0.009 | 1.123 ± 0.153 / 0.552 ± 0.014 | 0.390 ± 0.026 / 0.197 ± 0.009 | 3,945 |
| Electricity | all | 2-3 | 0.566 ± 0.087 / 0.265 ± 0.011 | 1.041 ± 0.064 / 0.570 ± 0.020 | 0.784 ± 0.028 / 0.433 ± 0.024 | 4,094 |
| Electricity | truth > 0 | 1 | 0.414 ± 0.034 / 0.198 ± 0.009 | 1.118 ± 0.154 / 0.555 ± 0.015 | 0.389 ± 0.027 / 0.198 ± 0.009 | 3,919 |
| Electricity | truth > 0 | 2-3 | 0.566 ± 0.090 / 0.267 ± 0.011 | 1.040 ± 0.060 / 0.575 ± 0.020 | 0.785 ± 0.029 / 0.436 ± 0.026 | 4,066 |
| PV | all | 1 | 0.580 ± 0.036 / 0.239 ± 0.065 | 0.993 ± 0.144 / 0.039 ± 0.031 | 0.578 ± 0.036 / 0.239 ± 0.066 | 9,696 |
| PV | all | 2-3 | 0.924 ± 0.089 / 0.516 ± 0.194 | 1.005 ± 0.194 / 0.035 ± 0.037 | 0.789 ± 0.115 / 0.078 ± 0.064 | 9,744 |
| PV | truth > 0 | 1 | 0.902 ± 0.039 / 0.685 ± 0.015 | 1.534 ± 0.262 / 0.465 ± 0.096 | 0.903 ± 0.039 / 0.686 ± 0.015 | 6,098 |
| PV | truth > 0 | 2-3 | 1.421 ± 0.081 / 1.245 ± 0.067 | 1.578 ± 0.256 / 0.445 ± 0.105 | 1.257 ± 0.140 / 0.625 ± 0.092 | 6,002 |
| PV | daytime | 1 | 1.027 ± 0.042 / 0.775 ± 0.024 | 1.754 ± 0.285 / 0.612 ± 0.123 | 1.022 ± 0.044 / 0.776 ± 0.024 | 5,389 |
| PV | daytime | 2-3 | 1.612 ± 0.094 / 1.389 ± 0.090 | 1.806 ± 0.281 / 0.594 ± 0.110 | 1.422 ± 0.148 / 0.787 ± 0.089 | 5,288 |
| Cooling | all | 1 | 0.309 ± 0.014 / 0.115 ± 0.003 | 1.296 ± 0.069 / 0.632 ± 0.016 | 0.302 ± 0.010 / 0.115 ± 0.003 | 3,857 |
| Cooling | all | 2-3 | 0.394 ± 0.015 / 0.173 ± 0.006 | 1.425 ± 0.167 / 0.655 ± 0.013 | 0.604 ± 0.013 / 0.275 ± 0.008 | 7,653 |
| Cooling | truth > 0 | 1 | 0.324 ± 0.013 / 0.129 ± 0.004 | 1.172 ± 0.030 / 0.680 ± 0.012 | 0.320 ± 0.011 / 0.129 ± 0.004 | 3,589 |
| Cooling | truth > 0 | 2-3 | 0.413 ± 0.014 / 0.190 ± 0.006 | 1.280 ± 0.082 / 0.702 ± 0.017 | 0.615 ± 0.019 / 0.294 ± 0.008 | 7,163 |
| Heat | all | 1 | 0.309 ± 0.020 / 0.000 ± 0.000 | 1.040 ± 0.050 / 0.000 ± 0.000 | 0.298 ± 0.019 / 0.000 ± 0.000 | 7,730 |
| Heat | all | 2-3 | 0.342 ± 0.033 / 0.000 ± 0.000 | 1.041 ± 0.090 / 0.000 ± 0.000 | 0.474 ± 0.038 / 0.040 ± 0.037 | 7,968 |
| Heat | truth > 0 | 1 | 0.417 ± 0.021 / 0.141 ± 0.005 | 1.297 ± 0.058 / 0.587 ± 0.024 | 0.414 ± 0.021 / 0.141 ± 0.005 | 4,844 |
| Heat | truth > 0 | 2-3 | 0.451 ± 0.037 / 0.166 ± 0.012 | 1.257 ± 0.078 / 0.583 ± 0.027 | 0.618 ± 0.023 / 0.269 ± 0.010 | 4,960 |

**Main result B (all gaps), 8 %:** FE mean ± s.d. / FE median ± s.d. over seeds (scaled, Eq. 13); cells = mean cells per seed (`dev_pooled_fill_error.csv`).

| Variable | Cells | Bin | C-snaive | C-HEEW | Cells per seed |
|---|---|---|---|---|---|
| Electricity | all | 1 | 1.123 ± 0.153 / 0.552 ± 0.014 | 0.390 ± 0.026 / 0.197 ± 0.009 | 3,945 |
| Electricity | all | 2-3 | 1.041 ± 0.064 / 0.570 ± 0.020 | 0.784 ± 0.028 / 0.433 ± 0.024 | 4,094 |
| Electricity | all | 4-24 | 1.147 ± 0.058 / 0.550 ± 0.007 | 0.866 ± 0.017 / 0.453 ± 0.004 | 119,895 |
| Electricity | all | >24 | 1.203 ± 0.024 / 0.617 ± 0.026 | 1.476 ± 0.167 / 0.746 ± 0.059 | 80,149 |
| Electricity | truth > 0 | 1 | 1.118 ± 0.154 / 0.555 ± 0.015 | 0.389 ± 0.027 / 0.198 ± 0.009 | 3,919 |
| Electricity | truth > 0 | 2-3 | 1.040 ± 0.060 / 0.575 ± 0.020 | 0.785 ± 0.029 / 0.436 ± 0.026 | 4,066 |
| Electricity | truth > 0 | 4-24 | 1.134 ± 0.060 / 0.551 ± 0.007 | 0.861 ± 0.015 / 0.454 ± 0.004 | 119,160 |
| Electricity | truth > 0 | >24 | 1.190 ± 0.031 / 0.619 ± 0.028 | 1.465 ± 0.167 / 0.747 ± 0.060 | 79,674 |
| PV | all | 1 | 0.993 ± 0.144 / 0.039 ± 0.031 | 0.578 ± 0.036 / 0.239 ± 0.066 | 9,696 |
| PV | all | 2-3 | 1.005 ± 0.194 / 0.035 ± 0.037 | 0.789 ± 0.115 / 0.078 ± 0.064 | 9,744 |
| PV | all | 4-24 | 1.062 ± 0.053 / 0.024 ± 0.009 | 0.753 ± 0.093 / 0.019 ± 0.005 | 67,301 |
| PV | all | >24 | 1.151 ± 0.137 / 0.020 ± 0.005 | 0.734 ± 0.134 / 0.014 ± 0.003 | 7,773 |
| PV | truth > 0 | 1 | 1.534 ± 0.262 / 0.465 ± 0.096 | 0.903 ± 0.039 / 0.686 ± 0.015 | 6,098 |
| PV | truth > 0 | 2-3 | 1.578 ± 0.256 / 0.445 ± 0.105 | 1.257 ± 0.140 / 0.625 ± 0.092 | 6,002 |
| PV | truth > 0 | 4-24 | 1.651 ± 0.108 / 0.467 ± 0.023 | 1.181 ± 0.142 / 0.291 ± 0.033 | 41,958 |
| PV | truth > 0 | >24 | 1.720 ± 0.128 / 0.517 ± 0.035 | 1.206 ± 0.215 / 0.315 ± 0.053 | 4,647 |
| PV | daytime | 1 | 1.754 ± 0.285 / 0.612 ± 0.123 | 1.022 ± 0.044 / 0.776 ± 0.024 | 5,389 |
| PV | daytime | 2-3 | 1.806 ± 0.281 / 0.594 ± 0.110 | 1.422 ± 0.148 / 0.787 ± 0.089 | 5,288 |
| PV | daytime | 4-24 | 1.881 ± 0.107 / 0.608 ± 0.034 | 1.328 ± 0.160 / 0.407 ± 0.051 | 37,102 |
| PV | daytime | >24 | 2.012 ± 0.147 / 0.615 ± 0.062 | 1.309 ± 0.248 / 0.388 ± 0.083 | 4,254 |
| Cooling | all | 1 | 1.295 ± 0.069 / 0.631 ± 0.015 | 0.304 ± 0.010 / 0.115 ± 0.003 | 3,864 |
| Cooling | all | 2-3 | 1.424 ± 0.166 / 0.654 ± 0.012 | 0.605 ± 0.015 / 0.275 ± 0.008 | 7,669 |
| Cooling | all | 4-24 | 1.365 ± 0.035 / 0.647 ± 0.017 | 0.671 ± 0.014 / 0.309 ± 0.007 | 68,179 |
| Cooling | all | >24 | 1.104 ± 0.022 / 0.632 ± 0.027 | 0.902 ± 0.047 / 0.502 ± 0.019 | 40,526 |
| Cooling | truth > 0 | 1 | 1.171 ± 0.030 / 0.679 ± 0.011 | 0.322 ± 0.011 / 0.130 ± 0.004 | 3,597 |
| Cooling | truth > 0 | 2-3 | 1.279 ± 0.081 / 0.701 ± 0.017 | 0.616 ± 0.020 / 0.294 ± 0.008 | 7,177 |
| Cooling | truth > 0 | 4-24 | 1.170 ± 0.042 / 0.696 ± 0.014 | 0.685 ± 0.016 / 0.334 ± 0.006 | 63,359 |
| Cooling | truth > 0 | >24 | 1.091 ± 0.021 / 0.678 ± 0.023 | 0.905 ± 0.047 / 0.520 ± 0.015 | 38,122 |
| Heat | all | 1 | 1.040 ± 0.050 / 0.000 ± 0.000 | 0.298 ± 0.019 / 0.000 ± 0.000 | 7,730 |
| Heat | all | 2-3 | 1.041 ± 0.090 / 0.000 ± 0.000 | 0.474 ± 0.038 / 0.040 ± 0.037 | 7,968 |
| Heat | all | 4-24 | 0.794 ± 0.064 / 0.000 ± 0.000 | 0.442 ± 0.028 / 0.000 ± 0.000 | 52,477 |
| Heat | all | >24 | 1.023 ± 0.343 / 0.141 ± 0.227 | 3.117 ± 1.143 / 0.684 ± 0.236 | 20,526 |
| Heat | truth > 0 | 1 | 1.297 ± 0.058 / 0.587 ± 0.024 | 0.414 ± 0.021 / 0.141 ± 0.005 | 4,844 |
| Heat | truth > 0 | 2-3 | 1.257 ± 0.078 / 0.583 ± 0.027 | 0.618 ± 0.023 / 0.269 ± 0.010 | 4,960 |
| Heat | truth > 0 | 4-24 | 1.049 ± 0.057 / 0.484 ± 0.044 | 0.607 ± 0.026 / 0.270 ± 0.007 | 30,581 |
| Heat | truth > 0 | >24 | 1.442 ± 0.357 / 0.804 ± 0.382 | 2.437 ± 0.515 / 1.392 ± 0.208 | 9,418 |

**Coverage at 8 %** (share of injected cells filled; mean ± s.d. over seeds; `dev_pooled_coverage.csv`):

| Variable | C-lin | C-snaive | C-HEEW | C-lin by bin 1 / 2–3 / 4–24 / > 24 h |
|---|---|---|---|---|
| Electricity | 0.0386 ± 0.0017 | 1.0000 ± 0.0000 | 0.9991 ± 0.0001 | 0.9999 / 1.0000 / 0.0000 / 0.0000 |
| PV | 0.2057 ± 0.0310 | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 | 1.0000 / 1.0000 / 0.0000 / 0.0000 |
| Cooling | 0.0955 ± 0.0026 | 1.0000 ± 0.0000 | 0.9978 ± 0.0002 | 0.9980 / 0.9979 / 0.0000 / 0.0000 |
| Heat | 0.1767 ± 0.0218 | 1.0000 ± 0.0000 | 0.9991 ± 0.0019 | 1.0000 / 1.0000 / 0.0000 / 0.0000 |

**VRR** (D31; share of reference cells deleted or replaced; mean ± s.d. over seeds; all years; `dev_pooled_vrr.csv`). C0, C-lin and C-snaive: 0 in every run.

| Variable | Rate | C-HEEW total | C-HEEW M = 1 | C-HEEW code 3 | C-BDG2 total | C-BDG2 M = 1 | C-BDG2 code 3 |
|---|---|---|---|---|---|---|---|
| Electricity | 0.5 % | 0.141 % ± 0.004 % | 0.002 % ± 0.004 % | 99.82 % ± 0.18 % | 0.382 % ± 0.007 % | 0.334 % ± 0.007 % | 34.58 % ± 0.04 % |
| Electricity | 2 % | 0.141 % ± 0.002 % | 0.001 % ± 0.001 % | 99.50 % ± 0.94 % | 0.380 % ± 0.003 % | 0.332 % ± 0.003 % | 34.50 % ± 0.07 % |
| Electricity | 8 % | 0.138 % ± 0.005 % | 0.001 % ± 0.000 % | 96.85 % ± 3.60 % | 0.376 % ± 0.002 % | 0.327 % ± 0.002 % | 34.18 % ± 0.09 % |
| PV | 0.5 % | 0.434 % ± 0.001 % | 0.001 % ± 0.001 % | 99.97 % ± 0.06 % | 1.673 % ± 0.237 % | 1.607 % ± 0.238 % | 17.05 % ± 0.02 % |
| PV | 2 % | 0.437 % ± 0.001 % | 0.003 % ± 0.001 % | 99.70 % ± 0.00 % | 1.684 % ± 0.125 % | 1.617 % ± 0.125 % | 17.04 % ± 0.00 % |
| PV | 8 % | 0.444 % ± 0.002 % | 0.009 % ± 0.003 % | 98.01 % ± 0.26 % | 1.797 % ± 0.060 % | 1.730 % ± 0.060 % | 16.95 % ± 0.00 % |
| Cooling | 0.5 % | 0.643 % ± 0.000 % | 0.001 % ± 0.000 % | 99.93 % ± 0.03 % | 0.616 % ± 0.002 % | 0.362 % ± 0.002 % | 39.80 % ± 0.01 % |
| Cooling | 2 % | 0.646 % ± 0.001 % | 0.002 % ± 0.000 % | 99.77 % ± 0.05 % | 0.618 % ± 0.002 % | 0.364 % ± 0.002 % | 39.76 % ± 0.01 % |
| Cooling | 8 % | 0.657 % ± 0.000 % | 0.008 % ± 0.001 % | 99.17 % ± 0.12 % | 0.623 % ± 0.004 % | 0.366 % ± 0.003 % | 39.66 % ± 0.01 % |
| Heat | 0.5 % | 1.573 % ± 0.001 % | 0.000 % ± 0.000 % | 100.00 % ± 0.00 % | 1.151 % ± 0.003 % | 0.671 % ± 0.002 % | 31.19 % ± 0.07 % |
| Heat | 2 % | 1.580 % ± 0.000 % | 0.000 % ± 0.000 % | 100.00 % ± 0.00 % | 1.149 % ± 0.002 % | 0.669 % ± 0.002 % | 31.05 % ± 0.07 % |
| Heat | 8 % | 1.462 % ± 0.154 % | 0.000 % ± 0.000 % | 90.80 % ± 9.54 % | 1.145 % ± 0.011 % | 0.664 % ± 0.011 % | 30.50 % ± 0.08 % |

VRR in 2014–2017 at 8 % (mean over seeds): E C-HEEW 0.170 % (M = 1 0.000 %, code 3 96.68 %); E C-BDG2 0.438 % (M = 1 0.393 %, code 3 25.93 %); PV C-HEEW 0.414 % (M = 1 0.015 %, code 3 98.67 %); PV C-BDG2 3.097 % (M = 1 2.993 %, code 3 28.71 %); C C-HEEW 0.697 % (M = 1 0.008 %, code 3 99.74 %); C C-BDG2 0.761 % (M = 1 0.424 %, code 3 49.16 %); H C-HEEW 1.156 % (M = 1 0.000 %, code 3 96.72 %); H C-BDG2 1.361 % (M = 1 0.856 %, code 3 43.12 %).

**Fill error by hard-case tag at 8 %** (all cells; FE mean, mean ± s.d. over seeds; `dev_pooled_fill_error_by_tag.csv`):

| Variable | Tag | Gaps per seed | A: C-lin | A: C-snaive | A: C-HEEW | B: C-snaive | B: C-HEEW |
|---|---|---|---|---|---|---|---|
| Electricity | peak | 6,090 | 0.822 ± 0.154 | 1.406 ± 0.125 | 1.043 ± 0.063 | 1.204 ± 0.024 | 1.187 ± 0.083 |
| Electricity | holiday | 479 | 0.427 ± 0.046 | 1.884 ± 0.318 | 0.645 ± 0.101 | 1.390 ± 0.099 | 2.050 ± 0.336 |
| Electricity | season edge | 5,368 | 0.508 ± 0.088 | 1.087 ± 0.115 | 0.598 ± 0.029 | 1.259 ± 0.064 | 1.233 ± 0.119 |
| PV | peak | 3,858 | 1.714 ± 0.186 | 2.822 ± 0.369 | 1.795 ± 0.398 | 1.396 ± 0.032 | 0.979 ± 0.108 |
| PV | holiday | 616 | 0.550 ± 0.210 | 0.517 ± 0.274 | 0.391 ± 0.157 | 0.876 ± 0.298 | 0.623 ± 0.269 |
| PV | season edge | 6,543 | 0.726 ± 0.084 | 0.947 ± 0.176 | 0.623 ± 0.155 | 1.019 ± 0.054 | 0.712 ± 0.097 |
| Cooling | peak | 5,623 | 0.420 ± 0.019 | 2.389 ± 0.596 | 0.566 ± 0.045 | 1.348 ± 0.026 | 0.791 ± 0.036 |
| Cooling | holiday | 397 | 0.357 ± 0.085 | 1.762 ± 0.977 | 0.719 ± 0.209 | 1.183 ± 0.158 | 0.974 ± 0.169 |
| Cooling | season edge | 5,846 | 0.330 ± 0.011 | 1.677 ± 0.261 | 0.462 ± 0.031 | 1.360 ± 0.058 | 0.748 ± 0.042 |
| Heat | peak | 8,151 | 0.171 ± 0.019 | 0.667 ± 0.030 | 0.241 ± 0.030 | 0.801 ± 0.075 | 1.140 ± 0.234 |
| Heat | holiday | 579 | 0.309 ± 0.059 | 1.110 ± 0.225 | 0.488 ± 0.158 | 1.056 ± 0.390 | 3.161 ± 1.116 |
| Heat | season edge | 5,756 | 0.354 ± 0.023 | 1.120 ± 0.060 | 0.425 ± 0.032 | 0.962 ± 0.079 | 1.082 ± 0.744 |

**Holiday tag with targeted placement** (D33; FE mean, mean ± s.d. over seeds, all cells):

| Variable | Rate | Holiday gaps per seed | A: C-lin | A: C-snaive | A: C-HEEW | B: C-snaive | B: C-HEEW |
|---|---|---|---|---|---|---|---|
| Cooling | 0.5 % | 47 | 0.186 ± 0.106 | 1.500 ± 0.933 | 0.355 ± 0.235 | 1.215 ± 0.840 | 1.024 ± 0.567 |
| Electricity | 0.5 % | 40 | 0.409 ± 0.165 | 2.054 ± 0.637 | 0.918 ± 0.476 | 1.700 ± 0.462 | 2.574 ± 0.556 |
| Heat | 0.5 % | 51 | 0.288 ± 0.252 | 0.707 ± 0.481 | 0.345 ± 0.397 | 1.058 ± 1.012 | 2.882 ± 0.634 |
| PV | 0.5 % | 53 | 0.573 ± 0.217 | 0.797 ± 0.450 | 0.368 ± 0.090 | 0.947 ± 0.554 | 0.427 ± 0.140 |

## NB3 — test seeds 0–9, run once (D36, D37)

Source: `results/nb3_injection/test_*` (NB3 test-seed run 2026-12-06; 2045 checks true; runtime 165 min). Seeds 0–9, injection years 2014–2022, frozen settings 1–14 (D36). Pooled = mean ± sample s.d. over the 10 seeds of the per-seed value. Wilcoxon: paired signed-rank test across seeds on the per-seed FE mean, two-sided; cell = p (seeds where C-HEEW is lower / seeds); no multiplicity correction (594 tests in `test_wilcoxon.csv`, FE mean and FE median; Holm-adjusted p in the post-hoc subsection at the end of this section, D39). **The test seeds are spent (D37).**

| Quantity | Value | Source |
|---|---|---|
| Realised injected rate at 0.5 % (mean ± s.d.; min–max over seeds) | E 0.523 % ± 0.023 % (0.501 %–0.568 %); PV 0.515 % ± 0.014 % (0.501 %–0.536 %); C 0.523 % ± 0.037 % (0.500 %–0.608 %); H 0.599 % ± 0.072 % (0.503 %–0.734 %) | `test_pooled_injection.csv` |
| Realised injected rate at 2 % (mean ± s.d.; min–max over seeds) | E 2.013 % ± 0.014 % (2.000 %–2.047 %); PV 2.020 % ± 0.012 % (2.001 %–2.038 %); C 2.004 % ± 0.007 % (2.000 %–2.021 %); H 2.074 % ± 0.048 % (2.014 %–2.168 %) | `test_pooled_injection.csv` |
| Realised injected rate at 8 % (mean ± s.d.; min–max over seeds) | E 8.005 % ± 0.005 % (8.001 %–8.016 %); PV 8.014 % ± 0.011 % (8.001 %–8.027 %); C 8.002 % ± 0.002 % (8.000 %–8.005 %); H 7.985 % ± 0.036 % (7.931 %–8.024 %) | `test_pooled_injection.csv` |
| Groups that stopped short of their target (redraw limit, D36) | seed 0 H CN02 8 %: 6.21 % (4,891 of 6,299 target cells); seed 1 H CN02 8 %: 6.58 % (5,178 of 6,299 target cells); seed 3 H CN02 8 %: 6.03 % (4,750 of 6,299 target cells); seed 4 H CN02 8 %: 6.31 % (4,966 of 6,299 target cells); seed 9 H CN02 8 %: 6.17 % (4,856 of 6,299 target cells) | `test_injection.csv` |
| Gaps pooled over seeds at 0.5 %: all / peak / holiday / season edge | E 12,212 / 5,338 / 582 / 4,201; PV 18,505 / 3,912 / 714 / 7,651; C 23,936 / 8,826 / 1,042 / 9,623; H 10,584 / 5,736 / 404 / 3,209 | `test_holiday_counts.csv` |
| Gaps pooled over seeds at 2 %: all / peak / holiday / season edge | E 51,865 / 22,123 / 2,115 / 17,378; PV 72,273 / 15,168 / 2,601 / 27,300; C 97,755 / 35,816 / 3,948 / 38,942; H 43,397 / 22,813 / 1,515 / 15,347 | `test_holiday_counts.csv` |
| Gaps pooled over seeds at 8 %: all / peak / holiday / season edge | E 224,511 / 95,084 / 8,177 / 78,400; PV 287,654 / 59,198 / 9,124 / 107,160; C 416,870 / 153,591 / 15,861 / 163,609; H 252,128 / 133,801 / 7,589 / 90,749 | `test_holiday_counts.csv` |
| Holiday targeted placement (frozen D33 pairs): holiday gaps main + extra = pooled total (rate of the targeted matrix, min–max) | C 0.5 %: 1042 + 0 = 1042 (0.500 %–0.608 %); E 0.5 %: 582 + 31 = 613 (0.502 %–0.569 %); H 0.5 %: 404 + 123 = 527 (0.506 %–0.742 %); PV 0.5 %: 714 + 25 = 739 (0.501 %–0.536 %) | `test_holiday_targeted.csv` |

**Whole results (all gap-length bins pooled), all cells:** FE mean ± s.d. over seeds; Wilcoxon as above; result A = gaps ≤ 3 h, result B = all gaps (`test_pooled_fill_error.csv`, `test_wilcoxon.csv`, length_bin = all).

| Variable | Rate | A: C-lin | A: C-snaive | A: C-HEEW | A: p vs C-snaive | A: p vs C-lin | B: C-snaive | B: C-HEEW | B: p vs C-snaive |
|---|---|---|---|---|---|---|---|---|---|
| Electricity | 0.5 % | 0.499 ± 0.159 | 1.000 ± 0.069 | 0.558 ± 0.040 | 0.002 (10/10) | 0.084 (1/10) | 1.226 ± 0.142 | 1.192 ± 0.153 | 0.375 (7/10) |
| Electricity | 2 % | 0.457 ± 0.040 | 1.039 ± 0.063 | 0.591 ± 0.070 | 0.002 (10/10) | 0.002 (0/10) | 1.255 ± 0.173 | 1.172 ± 0.092 | 0.105 (8/10) |
| Electricity | 8 % | 0.522 ± 0.066 | 1.146 ± 0.100 | 0.588 ± 0.022 | 0.002 (10/10) | 0.014 (1/10) | 1.250 ± 0.052 | 1.090 ± 0.022 | 0.002 (10/10) |
| PV | 0.5 % | 0.688 ± 0.176 | 0.929 ± 0.331 | 0.582 ± 0.127 | 0.002 (10/10) | 0.002 (10/10) | 1.043 ± 0.230 | 0.718 ± 0.215 | 0.002 (10/10) |
| PV | 2 % | 0.717 ± 0.079 | 0.998 ± 0.155 | 0.615 ± 0.087 | 0.002 (10/10) | 0.010 (9/10) | 1.010 ± 0.116 | 0.663 ± 0.082 | 0.002 (10/10) |
| PV | 8 % | 0.732 ± 0.050 | 1.014 ± 0.082 | 0.640 ± 0.043 | 0.002 (10/10) | 0.002 (10/10) | 0.998 ± 0.048 | 0.673 ± 0.047 | 0.002 (10/10) |
| Cooling | 0.5 % | 0.331 ± 0.035 | 0.973 ± 0.074 | 0.416 ± 0.038 | 0.002 (10/10) | 0.002 (0/10) | 1.009 ± 0.176 | 0.785 ± 0.319 | 0.010 (8/10) |
| Cooling | 2 % | 0.333 ± 0.021 | 0.981 ± 0.028 | 0.416 ± 0.013 | 0.002 (10/10) | 0.002 (0/10) | 0.926 ± 0.054 | 0.686 ± 0.115 | 0.002 (10/10) |
| Cooling | 8 % | 0.334 ± 0.011 | 1.005 ± 0.021 | 0.439 ± 0.008 | 0.002 (10/10) | 0.002 (0/10) | 0.922 ± 0.016 | 0.637 ± 0.031 | 0.002 (10/10) |
| Heat | 0.5 % | 0.360 ± 0.076 | 1.185 ± 0.343 | 0.412 ± 0.082 | 0.002 (10/10) | 0.010 (2/10) | 1.451 ± 0.446 | 2.348 ± 1.033 | 0.027 (2/10) |
| Heat | 2 % | 0.376 ± 0.053 | 1.153 ± 0.209 | 0.419 ± 0.059 | 0.002 (10/10) | 0.002 (0/10) | 1.228 ± 0.311 | 2.134 ± 0.699 | 0.006 (1/10) |
| Heat | 8 % | 0.374 ± 0.024 | 1.138 ± 0.076 | 0.415 ± 0.031 | 0.002 (10/10) | 0.002 (0/10) | 0.991 ± 0.083 | 1.304 ± 0.401 | 0.037 (2/10) |

**Main result A (short gaps), 0.5 %:** FE mean ± s.d. over seeds (scaled, Eq. 13); Wilcoxon C-HEEW vs C-snaive and vs C-lin; cells = mean cells per seed (`test_pooled_fill_error.csv`, `test_wilcoxon.csv`).

| Variable | Cells | Bin | C-lin | C-snaive | C-HEEW | p vs C-snaive | p vs C-lin | Cells per seed |
|---|---|---|---|---|---|---|---|---|
| Electricity | all | 1 | 0.530 ± 0.557 | 1.007 ± 0.086 | 0.358 ± 0.036 | 0.002 (10/10) | 0.336 (4/10) | 286 |
| Electricity | all | 2-3 | 0.529 ± 0.073 | 0.986 ± 0.074 | 0.759 ± 0.100 | 0.002 (10/10) | 0.002 (0/10) | 307 |
| Electricity | truth > 0 | 1 | 0.531 ± 0.560 | 0.991 ± 0.079 | 0.359 ± 0.036 | 0.002 (10/10) | 0.593 (2/10) | 285 |
| Electricity | truth > 0 | 2-3 | 0.518 ± 0.071 | 0.988 ± 0.080 | 0.759 ± 0.099 | 0.002 (10/10) | 0.002 (0/10) | 305 |
| PV | all | 1 | 0.555 ± 0.156 | 0.870 ± 0.396 | 0.543 ± 0.172 | 0.010 (9/10) | 0.275 (7/10) | 934 |
| PV | all | 2-3 | 0.798 ± 0.334 | 0.929 ± 0.449 | 0.589 ± 0.228 | 0.004 (9/10) | 0.004 (9/10) | 887 |
| PV | truth > 0 | 1 | 0.878 ± 0.190 | 1.333 ± 0.451 | 0.864 ± 0.196 | 0.014 (8/10) | 0.322 (7/10) | 567 |
| PV | truth > 0 | 2-3 | 1.318 ± 0.396 | 1.541 ± 0.569 | 1.012 ± 0.303 | 0.004 (9/10) | 0.014 (8/10) | 505 |
| PV | daytime | 1 | 1.023 ± 0.169 | 1.522 ± 0.458 | 0.987 ± 0.187 | 0.014 (8/10) | 0.086 (7/10) | 493 |
| PV | daytime | 2-3 | 1.575 ± 0.511 | 1.799 ± 0.757 | 1.204 ± 0.411 | 0.004 (9/10) | 0.014 (8/10) | 439 |
| Cooling | all | 1 | 0.261 ± 0.023 | 0.995 ± 0.116 | 0.265 ± 0.024 | 0.002 (10/10) | 0.263 (2/10) | 631 |
| Cooling | all | 2-3 | 0.368 ± 0.052 | 0.959 ± 0.073 | 0.498 ± 0.054 | 0.002 (10/10) | 0.002 (0/10) | 1,165 |
| Cooling | truth > 0 | 1 | 0.295 ± 0.024 | 1.080 ± 0.114 | 0.299 ± 0.026 | 0.002 (10/10) | 0.263 (2/10) | 549 |
| Cooling | truth > 0 | 2-3 | 0.412 ± 0.052 | 1.061 ± 0.078 | 0.553 ± 0.055 | 0.002 (10/10) | 0.002 (0/10) | 1,008 |
| Heat | all | 1 | 0.337 ± 0.067 | 1.226 ± 0.563 | 0.324 ± 0.066 | 0.002 (10/10) | 0.859 (3/10) | 568 |
| Heat | all | 2-3 | 0.389 ± 0.095 | 1.126 ± 0.230 | 0.512 ± 0.094 | 0.002 (10/10) | 0.002 (0/10) | 462 |
| Heat | truth > 0 | 1 | 0.452 ± 0.088 | 1.450 ± 0.408 | 0.445 ± 0.073 | 0.002 (10/10) | 0.275 (3/10) | 367 |
| Heat | truth > 0 | 2-3 | 0.536 ± 0.091 | 1.366 ± 0.237 | 0.694 ± 0.094 | 0.002 (10/10) | 0.002 (0/10) | 284 |

**Main result B (all gaps), 0.5 %:** FE mean ± s.d. over seeds (scaled, Eq. 13); Wilcoxon C-HEEW vs C-snaive; cells = mean cells per seed (`test_pooled_fill_error.csv`, `test_wilcoxon.csv`).

| Variable | Cells | Bin | C-snaive | C-HEEW | p vs C-snaive | Cells per seed |
|---|---|---|---|---|---|---|
| Electricity | all | 1 | 1.007 ± 0.086 | 0.358 ± 0.036 | 0.002 (10/10) | 286 |
| Electricity | all | 2-3 | 0.986 ± 0.074 | 0.759 ± 0.100 | 0.002 (10/10) | 307 |
| Electricity | all | 4-24 | 1.290 ± 0.177 | 0.831 ± 0.025 | 0.002 (10/10) | 10,685 |
| Electricity | all | >24 | 1.177 ± 0.187 | 1.585 ± 0.288 | 0.002 (0/10) | 10,271 |
| Electricity | truth > 0 | 1 | 0.991 ± 0.079 | 0.359 ± 0.036 | 0.002 (10/10) | 285 |
| Electricity | truth > 0 | 2-3 | 0.988 ± 0.080 | 0.759 ± 0.099 | 0.002 (10/10) | 305 |
| Electricity | truth > 0 | 4-24 | 1.292 ± 0.180 | 0.831 ± 0.025 | 0.002 (10/10) | 10,633 |
| Electricity | truth > 0 | >24 | 1.178 ± 0.184 | 1.584 ± 0.297 | 0.002 (0/10) | 10,246 |
| PV | all | 1 | 0.870 ± 0.396 | 0.543 ± 0.172 | 0.010 (9/10) | 934 |
| PV | all | 2-3 | 0.929 ± 0.449 | 0.589 ± 0.228 | 0.004 (9/10) | 887 |
| PV | all | 4-24 | 1.088 ± 0.333 | 0.765 ± 0.295 | 0.020 (8/10) | 6,638 |
| PV | all | >24 | 0.968 ± 0.213 | 0.638 ± 0.088 | 0.002 (10/10) | 693 |
| PV | truth > 0 | 1 | 1.333 ± 0.451 | 0.864 ± 0.196 | 0.014 (8/10) | 567 |
| PV | truth > 0 | 2-3 | 1.541 ± 0.569 | 1.012 ± 0.303 | 0.004 (9/10) | 505 |
| PV | truth > 0 | 4-24 | 1.638 ± 0.500 | 1.159 ± 0.418 | 0.020 (8/10) | 4,321 |
| PV | truth > 0 | >24 | 1.540 ± 0.266 | 1.066 ± 0.166 | 0.002 (10/10) | 411 |
| PV | daytime | 1 | 1.522 ± 0.458 | 0.987 ± 0.187 | 0.014 (8/10) | 493 |
| PV | daytime | 2-3 | 1.799 ± 0.757 | 1.204 ± 0.411 | 0.004 (9/10) | 439 |
| PV | daytime | 4-24 | 1.797 ± 0.534 | 1.268 ± 0.444 | 0.020 (8/10) | 3,935 |
| PV | daytime | >24 | 1.757 ± 0.389 | 1.152 ± 0.153 | 0.002 (10/10) | 376 |
| Cooling | all | 1 | 0.995 ± 0.116 | 0.265 ± 0.024 | 0.002 (10/10) | 631 |
| Cooling | all | 2-3 | 0.960 ± 0.074 | 0.499 ± 0.053 | 0.002 (10/10) | 1,165 |
| Cooling | all | 4-24 | 0.931 ± 0.054 | 0.500 ± 0.034 | 0.002 (10/10) | 10,680 |
| Cooling | all | >24 | 1.066 ± 0.311 | 1.098 ± 0.569 | 0.922 (7/10) | 9,592 |
| Cooling | truth > 0 | 1 | 1.080 ± 0.114 | 0.300 ± 0.025 | 0.002 (10/10) | 549 |
| Cooling | truth > 0 | 2-3 | 1.061 ± 0.078 | 0.554 ± 0.054 | 0.002 (10/10) | 1,008 |
| Cooling | truth > 0 | 4-24 | 1.022 ± 0.069 | 0.550 ± 0.034 | 0.002 (10/10) | 9,172 |
| Cooling | truth > 0 | >24 | 1.256 ± 0.409 | 1.131 ± 0.509 | 0.049 (8/10) | 7,795 |
| Heat | all | 1 | 1.226 ± 0.563 | 0.324 ± 0.066 | 0.002 (10/10) | 568 |
| Heat | all | 2-3 | 1.126 ± 0.230 | 0.512 ± 0.094 | 0.002 (10/10) | 462 |
| Heat | all | 4-24 | 1.035 ± 0.525 | 0.481 ± 0.215 | 0.002 (10/10) | 3,575 |
| Heat | all | >24 | 1.965 ± 1.270 | 3.560 ± 1.383 | 0.002 (0/10) | 7,703 |
| Heat | truth > 0 | 1 | 1.450 ± 0.408 | 0.445 ± 0.073 | 0.002 (10/10) | 367 |
| Heat | truth > 0 | 2-3 | 1.366 ± 0.237 | 0.694 ± 0.094 | 0.002 (10/10) | 284 |
| Heat | truth > 0 | 4-24 | 1.354 ± 0.649 | 0.696 ± 0.252 | 0.002 (10/10) | 2,097 |
| Heat | truth > 0 | >24 | 2.442 ± 1.332 | 3.365 ± 1.495 | 0.037 (2/10) | 5,359 |

**Main result A (short gaps), 2 %:** FE mean ± s.d. over seeds (scaled, Eq. 13); Wilcoxon C-HEEW vs C-snaive and vs C-lin; cells = mean cells per seed (`test_pooled_fill_error.csv`, `test_wilcoxon.csv`).

| Variable | Cells | Bin | C-lin | C-snaive | C-HEEW | p vs C-snaive | p vs C-lin | Cells per seed |
|---|---|---|---|---|---|---|---|---|
| Electricity | all | 1 | 0.417 ± 0.114 | 1.060 ± 0.149 | 0.372 ± 0.015 | 0.002 (10/10) | 0.176 (5/10) | 1,319 |
| Electricity | all | 2-3 | 0.507 ± 0.052 | 1.015 ± 0.070 | 0.798 ± 0.078 | 0.002 (10/10) | 0.002 (0/10) | 1,355 |
| Electricity | truth > 0 | 1 | 0.414 ± 0.116 | 1.056 ± 0.147 | 0.369 ± 0.015 | 0.002 (10/10) | 0.673 (4/10) | 1,312 |
| Electricity | truth > 0 | 2-3 | 0.503 ± 0.051 | 1.012 ± 0.066 | 0.795 ± 0.074 | 0.002 (10/10) | 0.002 (0/10) | 1,347 |
| PV | all | 1 | 0.568 ± 0.106 | 1.031 ± 0.291 | 0.556 ± 0.109 | 0.002 (10/10) | 0.002 (10/10) | 3,668 |
| PV | all | 2-3 | 0.876 ± 0.172 | 0.953 ± 0.197 | 0.669 ± 0.193 | 0.004 (9/10) | 0.010 (9/10) | 3,400 |
| PV | truth > 0 | 1 | 0.895 ± 0.125 | 1.603 ± 0.378 | 0.884 ± 0.125 | 0.002 (10/10) | 0.006 (9/10) | 2,257 |
| PV | truth > 0 | 2-3 | 1.393 ± 0.141 | 1.533 ± 0.223 | 1.098 ± 0.257 | 0.010 (8/10) | 0.014 (8/10) | 2,023 |
| PV | daytime | 1 | 1.011 ± 0.117 | 1.810 ± 0.389 | 0.987 ± 0.121 | 0.002 (10/10) | 0.002 (10/10) | 2,008 |
| PV | daytime | 2-3 | 1.592 ± 0.144 | 1.764 ± 0.278 | 1.250 ± 0.281 | 0.010 (8/10) | 0.010 (9/10) | 1,793 |
| Cooling | all | 1 | 0.267 ± 0.011 | 1.007 ± 0.056 | 0.268 ± 0.013 | 0.002 (10/10) | 0.375 (3/10) | 2,549 |
| Cooling | all | 2-3 | 0.367 ± 0.032 | 0.968 ± 0.046 | 0.494 ± 0.017 | 0.002 (10/10) | 0.002 (0/10) | 4,852 |
| Cooling | truth > 0 | 1 | 0.298 ± 0.012 | 1.084 ± 0.052 | 0.299 ± 0.014 | 0.002 (10/10) | 0.322 (3/10) | 2,226 |
| Cooling | truth > 0 | 2-3 | 0.414 ± 0.034 | 1.065 ± 0.061 | 0.548 ± 0.022 | 0.002 (10/10) | 0.002 (0/10) | 4,204 |
| Heat | all | 1 | 0.370 ± 0.088 | 1.161 ± 0.224 | 0.333 ± 0.089 | 0.002 (10/10) | 0.004 (9/10) | 2,359 |
| Heat | all | 2-3 | 0.390 ± 0.058 | 1.150 ± 0.210 | 0.519 ± 0.076 | 0.002 (10/10) | 0.002 (0/10) | 2,096 |
| Heat | truth > 0 | 1 | 0.479 ± 0.121 | 1.415 ± 0.213 | 0.463 ± 0.116 | 0.002 (10/10) | 0.020 (8/10) | 1,530 |
| Heat | truth > 0 | 2-3 | 0.522 ± 0.068 | 1.426 ± 0.241 | 0.704 ± 0.095 | 0.002 (10/10) | 0.002 (0/10) | 1,329 |

**Main result B (all gaps), 2 %:** FE mean ± s.d. over seeds (scaled, Eq. 13); Wilcoxon C-HEEW vs C-snaive; cells = mean cells per seed (`test_pooled_fill_error.csv`, `test_wilcoxon.csv`).

| Variable | Cells | Bin | C-snaive | C-HEEW | p vs C-snaive | Cells per seed |
|---|---|---|---|---|---|---|
| Electricity | all | 1 | 1.060 ± 0.149 | 0.372 ± 0.015 | 0.002 (10/10) | 1,319 |
| Electricity | all | 2-3 | 1.015 ± 0.070 | 0.798 ± 0.078 | 0.002 (10/10) | 1,355 |
| Electricity | all | 4-24 | 1.186 ± 0.117 | 0.839 ± 0.013 | 0.002 (10/10) | 43,616 |
| Electricity | all | >24 | 1.362 ± 0.351 | 1.612 ± 0.212 | 0.084 (2/10) | 36,635 |
| Electricity | truth > 0 | 1 | 1.056 ± 0.147 | 0.370 ± 0.015 | 0.002 (10/10) | 1,312 |
| Electricity | truth > 0 | 2-3 | 1.012 ± 0.066 | 0.795 ± 0.074 | 0.002 (10/10) | 1,347 |
| Electricity | truth > 0 | 4-24 | 1.183 ± 0.118 | 0.838 ± 0.014 | 0.002 (10/10) | 43,440 |
| Electricity | truth > 0 | >24 | 1.361 ± 0.352 | 1.612 ± 0.212 | 0.084 (2/10) | 36,552 |
| PV | all | 1 | 1.031 ± 0.291 | 0.556 ± 0.109 | 0.002 (10/10) | 3,668 |
| PV | all | 2-3 | 0.953 ± 0.197 | 0.669 ± 0.193 | 0.004 (9/10) | 3,400 |
| PV | all | 4-24 | 1.016 ± 0.140 | 0.676 ± 0.101 | 0.002 (10/10) | 26,181 |
| PV | all | >24 | 0.983 ± 0.124 | 0.639 ± 0.047 | 0.002 (10/10) | 2,674 |
| PV | truth > 0 | 1 | 1.603 ± 0.378 | 0.884 ± 0.125 | 0.002 (10/10) | 2,257 |
| PV | truth > 0 | 2-3 | 1.533 ± 0.223 | 1.098 ± 0.257 | 0.010 (8/10) | 2,023 |
| PV | truth > 0 | 4-24 | 1.642 ± 0.236 | 1.101 ± 0.177 | 0.002 (10/10) | 15,847 |
| PV | truth > 0 | >24 | 1.582 ± 0.156 | 1.094 ± 0.087 | 0.002 (10/10) | 1,531 |
| PV | daytime | 1 | 1.810 ± 0.389 | 0.987 ± 0.121 | 0.002 (10/10) | 2,008 |
| PV | daytime | 2-3 | 1.764 ± 0.278 | 1.250 ± 0.281 | 0.010 (8/10) | 1,793 |
| PV | daytime | 4-24 | 1.864 ± 0.282 | 1.239 ± 0.204 | 0.002 (10/10) | 14,102 |
| PV | daytime | >24 | 1.762 ± 0.221 | 1.144 ± 0.079 | 0.002 (10/10) | 1,458 |
| Cooling | all | 1 | 1.006 ± 0.056 | 0.269 ± 0.013 | 0.002 (10/10) | 2,550 |
| Cooling | all | 2-3 | 0.969 ± 0.046 | 0.494 ± 0.017 | 0.002 (10/10) | 4,856 |
| Cooling | all | 4-24 | 0.933 ± 0.029 | 0.512 ± 0.016 | 0.002 (10/10) | 43,062 |
| Cooling | all | >24 | 0.899 ± 0.128 | 0.944 ± 0.242 | 0.695 (4/10) | 34,761 |
| Cooling | truth > 0 | 1 | 1.083 ± 0.052 | 0.300 ± 0.014 | 0.002 (10/10) | 2,227 |
| Cooling | truth > 0 | 2-3 | 1.065 ± 0.061 | 0.548 ± 0.022 | 0.002 (10/10) | 4,208 |
| Cooling | truth > 0 | 4-24 | 1.021 ± 0.037 | 0.565 ± 0.019 | 0.002 (10/10) | 37,053 |
| Cooling | truth > 0 | >24 | 1.026 ± 0.146 | 0.988 ± 0.207 | 0.275 (7/10) | 28,681 |
| Heat | all | 1 | 1.161 ± 0.224 | 0.333 ± 0.089 | 0.002 (10/10) | 2,359 |
| Heat | all | 2-3 | 1.150 ± 0.210 | 0.519 ± 0.076 | 0.002 (10/10) | 2,096 |
| Heat | all | 4-24 | 0.918 ± 0.254 | 0.442 ± 0.084 | 0.002 (10/10) | 12,995 |
| Heat | all | >24 | 1.600 ± 0.928 | 3.368 ± 0.778 | 0.004 (1/10) | 25,408 |
| Heat | truth > 0 | 1 | 1.415 ± 0.213 | 0.463 ± 0.116 | 0.002 (10/10) | 1,530 |
| Heat | truth > 0 | 2-3 | 1.426 ± 0.241 | 0.704 ± 0.095 | 0.002 (10/10) | 1,329 |
| Heat | truth > 0 | 4-24 | 1.184 ± 0.260 | 0.641 ± 0.112 | 0.002 (10/10) | 7,710 |
| Heat | truth > 0 | >24 | 2.124 ± 1.220 | 3.085 ± 1.208 | 0.010 (2/10) | 15,504 |

**Main result A (short gaps), 8 %:** FE mean ± s.d. over seeds (scaled, Eq. 13); Wilcoxon C-HEEW vs C-snaive and vs C-lin; cells = mean cells per seed (`test_pooled_fill_error.csv`, `test_wilcoxon.csv`).

| Variable | Cells | Bin | C-lin | C-snaive | C-HEEW | p vs C-snaive | p vs C-lin | Cells per seed |
|---|---|---|---|---|---|---|---|---|
| Electricity | all | 1 | 0.436 ± 0.053 | 1.173 ± 0.155 | 0.382 ± 0.019 | 0.002 (10/10) | 0.020 (8/10) | 5,826 |
| Electricity | all | 2-3 | 0.608 ± 0.129 | 1.118 ± 0.095 | 0.793 ± 0.031 | 0.002 (10/10) | 0.006 (1/10) | 5,885 |
| Electricity | truth > 0 | 1 | 0.433 ± 0.053 | 1.168 ± 0.157 | 0.381 ± 0.019 | 0.002 (10/10) | 0.027 (7/10) | 5,796 |
| Electricity | truth > 0 | 2-3 | 0.604 ± 0.129 | 1.112 ± 0.095 | 0.788 ± 0.030 | 0.002 (10/10) | 0.006 (1/10) | 5,854 |
| PV | all | 1 | 0.569 ± 0.051 | 1.012 ± 0.144 | 0.559 ± 0.052 | 0.002 (10/10) | 0.002 (10/10) | 14,524 |
| PV | all | 2-3 | 0.901 ± 0.078 | 1.018 ± 0.109 | 0.724 ± 0.084 | 0.002 (10/10) | 0.002 (10/10) | 13,960 |
| PV | truth > 0 | 1 | 0.918 ± 0.066 | 1.606 ± 0.219 | 0.908 ± 0.063 | 0.002 (10/10) | 0.002 (10/10) | 8,765 |
| PV | truth > 0 | 2-3 | 1.397 ± 0.062 | 1.596 ± 0.167 | 1.148 ± 0.091 | 0.002 (10/10) | 0.002 (10/10) | 8,551 |
| PV | daytime | 1 | 1.043 ± 0.066 | 1.838 ± 0.239 | 1.023 ± 0.065 | 0.002 (10/10) | 0.002 (10/10) | 7,776 |
| PV | daytime | 2-3 | 1.580 ± 0.053 | 1.825 ± 0.212 | 1.287 ± 0.101 | 0.002 (10/10) | 0.002 (10/10) | 7,629 |
| Cooling | all | 1 | 0.278 ± 0.009 | 1.030 ± 0.026 | 0.281 ± 0.010 | 0.002 (10/10) | 0.064 (2/10) | 10,551 |
| Cooling | all | 2-3 | 0.362 ± 0.016 | 0.993 ± 0.038 | 0.519 ± 0.011 | 0.002 (10/10) | 0.002 (0/10) | 20,900 |
| Cooling | truth > 0 | 1 | 0.311 ± 0.010 | 1.105 ± 0.017 | 0.315 ± 0.010 | 0.002 (10/10) | 0.037 (1/10) | 9,209 |
| Cooling | truth > 0 | 2-3 | 0.408 ± 0.017 | 1.087 ± 0.038 | 0.572 ± 0.013 | 0.002 (10/10) | 0.002 (0/10) | 18,105 |
| Heat | all | 1 | 0.356 ± 0.020 | 1.153 ± 0.077 | 0.333 ± 0.027 | 0.002 (10/10) | 0.037 (9/10) | 13,258 |
| Heat | all | 2-3 | 0.395 ± 0.036 | 1.123 ± 0.094 | 0.507 ± 0.042 | 0.002 (10/10) | 0.002 (0/10) | 11,811 |
| Heat | truth > 0 | 1 | 0.468 ± 0.029 | 1.405 ± 0.074 | 0.462 ± 0.039 | 0.002 (10/10) | 0.160 (7/10) | 8,585 |
| Heat | truth > 0 | 2-3 | 0.514 ± 0.037 | 1.345 ± 0.081 | 0.670 ± 0.045 | 0.002 (10/10) | 0.002 (0/10) | 7,554 |

**Main result B (all gaps), 8 %:** FE mean ± s.d. over seeds (scaled, Eq. 13); Wilcoxon C-HEEW vs C-snaive; cells = mean cells per seed (`test_pooled_fill_error.csv`, `test_wilcoxon.csv`).

| Variable | Cells | Bin | C-snaive | C-HEEW | p vs C-snaive | Cells per seed |
|---|---|---|---|---|---|---|
| Electricity | all | 1 | 1.173 ± 0.155 | 0.382 ± 0.019 | 0.002 (10/10) | 5,826 |
| Electricity | all | 2-3 | 1.118 ± 0.095 | 0.793 ± 0.031 | 0.002 (10/10) | 5,886 |
| Electricity | all | 4-24 | 1.196 ± 0.034 | 0.857 ± 0.009 | 0.002 (10/10) | 186,185 |
| Electricity | all | >24 | 1.337 ± 0.135 | 1.464 ± 0.049 | 0.027 (2/10) | 131,939 |
| Electricity | truth > 0 | 1 | 1.168 ± 0.157 | 0.381 ± 0.019 | 0.002 (10/10) | 5,796 |
| Electricity | truth > 0 | 2-3 | 1.113 ± 0.094 | 0.789 ± 0.030 | 0.002 (10/10) | 5,855 |
| Electricity | truth > 0 | 4-24 | 1.192 ± 0.034 | 0.855 ± 0.009 | 0.002 (10/10) | 185,360 |
| Electricity | truth > 0 | >24 | 1.336 ± 0.134 | 1.463 ± 0.048 | 0.027 (2/10) | 131,509 |
| PV | all | 1 | 1.012 ± 0.144 | 0.559 ± 0.052 | 0.002 (10/10) | 14,524 |
| PV | all | 2-3 | 1.018 ± 0.109 | 0.724 ± 0.084 | 0.002 (10/10) | 13,960 |
| PV | all | 4-24 | 0.993 ± 0.060 | 0.685 ± 0.061 | 0.002 (10/10) | 102,526 |
| PV | all | >24 | 1.004 ± 0.112 | 0.652 ± 0.046 | 0.002 (10/10) | 11,506 |
| PV | truth > 0 | 1 | 1.606 ± 0.219 | 0.908 ± 0.063 | 0.002 (10/10) | 8,765 |
| PV | truth > 0 | 2-3 | 1.596 ± 0.167 | 1.148 ± 0.091 | 0.002 (10/10) | 8,551 |
| PV | truth > 0 | 4-24 | 1.594 ± 0.085 | 1.109 ± 0.089 | 0.002 (10/10) | 62,106 |
| PV | truth > 0 | >24 | 1.588 ± 0.091 | 1.102 ± 0.089 | 0.002 (10/10) | 6,640 |
| PV | daytime | 1 | 1.838 ± 0.239 | 1.023 ± 0.065 | 0.002 (10/10) | 7,776 |
| PV | daytime | 2-3 | 1.825 ± 0.212 | 1.287 ± 0.101 | 0.002 (10/10) | 7,629 |
| PV | daytime | 4-24 | 1.810 ± 0.103 | 1.246 ± 0.094 | 0.002 (10/10) | 55,218 |
| PV | daytime | >24 | 1.777 ± 0.164 | 1.164 ± 0.088 | 0.002 (10/10) | 6,302 |
| Cooling | all | 1 | 1.030 ± 0.026 | 0.282 ± 0.010 | 0.002 (10/10) | 10,560 |
| Cooling | all | 2-3 | 0.993 ± 0.039 | 0.519 ± 0.011 | 0.002 (10/10) | 20,919 |
| Cooling | all | 4-24 | 0.951 ± 0.009 | 0.541 ± 0.009 | 0.002 (10/10) | 184,516 |
| Cooling | all | >24 | 0.857 ± 0.047 | 0.826 ± 0.081 | 0.084 (9/10) | 124,599 |
| Cooling | truth > 0 | 1 | 1.104 ± 0.017 | 0.316 ± 0.010 | 0.002 (10/10) | 9,217 |
| Cooling | truth > 0 | 2-3 | 1.087 ± 0.038 | 0.572 ± 0.013 | 0.002 (10/10) | 18,123 |
| Cooling | truth > 0 | 4-24 | 1.045 ± 0.012 | 0.596 ± 0.008 | 0.002 (10/10) | 158,512 |
| Cooling | truth > 0 | >24 | 0.976 ± 0.052 | 0.890 ± 0.070 | 0.002 (10/10) | 103,180 |
| Heat | all | 1 | 1.153 ± 0.077 | 0.333 ± 0.027 | 0.002 (10/10) | 13,258 |
| Heat | all | 2-3 | 1.123 ± 0.094 | 0.507 ± 0.042 | 0.002 (10/10) | 11,811 |
| Heat | all | 4-24 | 0.853 ± 0.074 | 0.463 ± 0.049 | 0.002 (10/10) | 85,486 |
| Heat | all | >24 | 1.221 ± 0.445 | 2.958 ± 0.621 | 0.004 (1/10) | 54,794 |
| Heat | truth > 0 | 1 | 1.405 ± 0.074 | 0.462 ± 0.039 | 0.002 (10/10) | 8,585 |
| Heat | truth > 0 | 2-3 | 1.345 ± 0.081 | 0.670 ± 0.045 | 0.002 (10/10) | 7,554 |
| Heat | truth > 0 | 4-24 | 1.118 ± 0.082 | 0.644 ± 0.054 | 0.002 (10/10) | 50,842 |
| Heat | truth > 0 | >24 | 1.692 ± 0.670 | 2.744 ± 0.960 | 0.004 (1/10) | 32,514 |

**Main result B by C-HEEW fill method, 8 %** (D36, setting 14; all cells; share = the group's share of the bin's injected cells in buildings with a scale; FE mean ± s.d. over seeds on the group's result-B cells; for −1 cells, which C-HEEW leaves empty, C-snaive on the whole group; `test_pooled_fill_error_by_method.csv`):

| Variable | Bin | Fill method | Share | Result-B cells per seed | C-snaive | C-HEEW |
|---|---|---|---|---|---|---|
| Electricity | 1 | interpolated ±1 h | 99.89 % ± 0.16 % | 5,820 | 1.170 ± 0.157 | 0.378 ± 0.013 |
| Electricity | 1 | interpolated ±24/168/720 h | 0.11 % ± 0.16 % | 6 | 6.245 ± 4.821 | 3.568 ± 2.499 |
| Electricity | 1 | random draw | 0.00 % ± 0.00 % | 0 | 0.020 | 2.868 |
| Electricity | 1 | −1 (deleted) | 0.00 % ± 0.01 % | 0 | 0.388 ± 0.032 (whole group) | – |
| Electricity | 2-3 | interpolated ±1 h | 44.69 % ± 0.60 % | 2,635 | 1.136 ± 0.126 | 0.641 ± 0.019 |
| Electricity | 2-3 | interpolated ±24/168/720 h | 55.04 % ± 0.80 % | 3,236 | 1.104 ± 0.087 | 0.901 ± 0.036 |
| Electricity | 2-3 | random draw | 0.24 % ± 0.38 % | 15 | 1.512 ± 0.820 | 4.460 ± 2.007 |
| Electricity | 2-3 | −1 (deleted) | 0.03 % ± 0.02 % | 0 | 1.193 ± 1.109 (whole group) | – |
| Electricity | 4-24 | interpolated ±1 h | 6.80 % ± 0.03 % | 12,664 | 1.207 ± 0.062 | 0.631 ± 0.006 |
| Electricity | 4-24 | interpolated ±24/168/720 h | 92.96 % ± 0.06 % | 173,153 | 1.185 ± 0.042 | 0.868 ± 0.009 |
| Electricity | 4-24 | random draw | 0.20 % ± 0.03 % | 368 | 6.070 ± 5.486 | 3.685 ± 0.552 |
| Electricity | 4-24 | −1 (deleted) | 0.04 % ± 0.02 % | 0 | 1.588 ± 0.690 (whole group) | – |
| Electricity | >24 | interpolated ±1 h | 0.99 % ± 0.04 % | 1,311 | 1.193 ± 0.204 | 0.656 ± 0.025 |
| Electricity | >24 | interpolated ±24/168/720 h | 89.26 % ± 1.73 % | 117,960 | 1.295 ± 0.104 | 1.222 ± 0.049 |
| Electricity | >24 | random draw | 9.56 % ± 1.70 % | 12,668 | 1.725 ± 0.503 | 3.835 ± 0.291 |
| Electricity | >24 | −1 (deleted) | 0.18 % ± 0.10 % | 0 | 1.102 ± 0.501 (whole group) | – |
| Electricity | all | interpolated ±1 h | 6.79 % ± 0.24 % | 22,430 | 1.188 ± 0.064 | 0.568 ± 0.005 |
| Electricity | all | interpolated ±24/168/720 h | 89.16 % ± 0.66 % | 294,354 | 1.228 ± 0.036 | 1.010 ± 0.022 |
| Electricity | all | random draw | 3.95 % ± 0.75 % | 13,051 | 1.845 ± 0.627 | 3.830 ± 0.283 |
| Electricity | all | −1 (deleted) | 0.10 % ± 0.04 % | 0 | 1.245 ± 0.332 (whole group) | – |
| PV | 1 | interpolated ±1 h | 99.87 % ± 0.02 % | 14,506 | 1.005 ± 0.145 | 0.557 ± 0.052 |
| PV | 1 | interpolated ±24/168/720 h | 0.12 % ± 0.03 % | 18 | 5.165 ± 3.111 | 1.623 ± 0.605 |
| PV | 1 | random draw | 0.01 % ± 0.00 % | 1 | 15.326 ± 24.516 | 3.321 ± 5.065 |
| PV | 1 | −1 (deleted) | 0.00 % ± 0.00 % | 0 | 0.028 ± 0.055 (whole group) | – |
| PV | 2-3 | interpolated ±1 h | 49.42 % ± 0.32 % | 6,898 | 1.022 ± 0.121 | 0.725 ± 0.077 |
| PV | 2-3 | interpolated ±24/168/720 h | 50.42 % ± 0.25 % | 7,040 | 1.003 ± 0.114 | 0.711 ± 0.094 |
| PV | 2-3 | random draw | 0.16 % ± 0.24 % | 22 | 18.253 ± 13.354 | 4.188 ± 2.060 |
| PV | 2-3 | −1 (deleted) | 0.00 % ± 0.00 % | 0 | 0.009 (whole group) | – |
| PV | 4-24 | interpolated ±1 h | 6.71 % ± 0.02 % | 6,876 | 1.090 ± 0.109 | 0.735 ± 0.090 |
| PV | 4-24 | interpolated ±24/168/720 h | 93.06 % ± 0.27 % | 95,412 | 0.985 ± 0.064 | 0.669 ± 0.061 |
| PV | 4-24 | random draw | 0.23 % ± 0.26 % | 238 | 2.139 ± 1.284 | 4.584 ± 1.359 |
| PV | 4-24 | −1 (deleted) | 0.01 % ± 0.01 % | 0 | 0.986 ± 0.773 (whole group) | – |
| PV | >24 | interpolated ±1 h | 3.93 % ± 0.04 % | 452 | 1.007 ± 0.358 | 0.651 ± 0.063 |
| PV | >24 | interpolated ±24/168/720 h | 95.85 % ± 0.19 % | 11,029 | 0.996 ± 0.117 | 0.646 ± 0.045 |
| PV | >24 | random draw | 0.21 % ± 0.17 % | 24 | 5.517 ± 9.745 | 3.743 ± 1.964 |
| PV | >24 | −1 (deleted) | 0.00 % ± 0.00 % | 0 | – (whole group) | – |
| PV | all | interpolated ±1 h | 20.16 % ± 0.76 % | 28,733 | 1.030 ± 0.077 | 0.642 ± 0.035 |
| PV | all | interpolated ±24/168/720 h | 79.63 % ± 0.79 % | 113,498 | 0.988 ± 0.056 | 0.669 ± 0.053 |
| PV | all | random draw | 0.20 % ± 0.17 % | 286 | 3.353 ± 3.582 | 4.465 ± 1.410 |
| PV | all | −1 (deleted) | 0.00 % ± 0.01 % | 0 | 0.429 ± 0.657 (whole group) | – |
| Cooling | 1 | interpolated ±1 h | 99.75 % ± 0.04 % | 10,534 | 1.024 ± 0.027 | 0.273 ± 0.009 |
| Cooling | 1 | interpolated ±24/168/720 h | 0.23 % ± 0.04 % | 24 | 3.529 ± 0.966 | 3.514 ± 0.985 |
| Cooling | 1 | random draw | 0.01 % ± 0.01 % | 1 | 2.198 ± 2.557 | 9.500 ± 7.048 |
| Cooling | 1 | −1 (deleted) | 0.01 % ± 0.00 % | 0 | 2.979 ± 2.128 (whole group) | – |
| Cooling | 2-3 | interpolated ±1 h | 40.70 % ± 0.22 % | 8,517 | 0.995 ± 0.036 | 0.417 ± 0.013 |
| Cooling | 2-3 | interpolated ±24/168/720 h | 59.17 % ± 0.24 % | 12,380 | 0.991 ± 0.041 | 0.583 ± 0.013 |
| Cooling | 2-3 | random draw | 0.10 % ± 0.03 % | 22 | 1.088 ± 0.613 | 4.374 ± 1.118 |
| Cooling | 2-3 | −1 (deleted) | 0.03 % ± 0.02 % | 0 | 1.612 ± 1.635 (whole group) | – |
| Cooling | 4-24 | interpolated ±1 h | 10.72 % ± 0.07 % | 19,783 | 0.958 ± 0.013 | 0.397 ± 0.006 |
| Cooling | 4-24 | interpolated ±24/168/720 h | 89.10 % ± 0.08 % | 164,442 | 0.950 ± 0.009 | 0.553 ± 0.009 |
| Cooling | 4-24 | random draw | 0.16 % ± 0.02 % | 292 | 0.973 ± 0.238 | 3.851 ± 0.422 |
| Cooling | 4-24 | −1 (deleted) | 0.03 % ± 0.01 % | 0 | 1.920 ± 0.957 (whole group) | – |
| Cooling | >24 | interpolated ±1 h | 1.53 % ± 0.06 % | 1,905 | 0.842 ± 0.026 | 0.402 ± 0.019 |
| Cooling | >24 | interpolated ±24/168/720 h | 93.88 % ± 2.02 % | 117,070 | 0.850 ± 0.033 | 0.712 ± 0.022 |
| Cooling | >24 | random draw | 4.45 % ± 2.09 % | 5,623 | 0.930 ± 0.325 | 3.284 ± 0.446 |
| Cooling | >24 | −1 (deleted) | 0.15 % ± 0.05 % | 0 | 0.962 ± 0.235 (whole group) | – |
| Cooling | all | interpolated ±1 h | 11.95 % ± 0.28 % | 40,739 | 0.977 ± 0.013 | 0.370 ± 0.004 |
| Cooling | all | interpolated ±24/168/720 h | 86.23 % ± 0.61 % | 293,917 | 0.912 ± 0.013 | 0.618 ± 0.009 |
| Cooling | all | random draw | 1.74 % ± 0.84 % | 5,938 | 0.940 ± 0.309 | 3.332 ± 0.423 |
| Cooling | all | −1 (deleted) | 0.07 % ± 0.02 % | 0 | 1.191 ± 0.260 (whole group) | – |
| Heat | 1 | interpolated ±1 h | 99.78 % ± 0.08 % | 13,230 | 1.137 ± 0.077 | 0.319 ± 0.018 |
| Heat | 1 | interpolated ±24/168/720 h | 0.20 % ± 0.05 % | 26 | 8.093 ± 5.254 | 4.722 ± 1.977 |
| Heat | 1 | random draw | 0.02 % ± 0.04 % | 2 | 21.291 ± 31.955 | 19.818 ± 5.706 |
| Heat | 1 | −1 (deleted) | 0.00 % ± 0.00 % | 0 | – (whole group) | – |
| Heat | 2-3 | interpolated ±1 h | 49.46 % ± 0.31 % | 5,840 | 1.116 ± 0.102 | 0.421 ± 0.034 |
| Heat | 2-3 | interpolated ±24/168/720 h | 50.49 % ± 0.33 % | 5,966 | 1.127 ± 0.091 | 0.584 ± 0.048 |
| Heat | 2-3 | random draw | 0.04 % ± 0.03 % | 5 | 4.124 ± 3.801 | 6.548 ± 7.038 |
| Heat | 2-3 | −1 (deleted) | 0.00 % ± 0.00 % | 0 | 0.441 (whole group) | – |
| Heat | 4-24 | interpolated ±1 h | 6.77 % ± 0.02 % | 5,790 | 0.849 ± 0.064 | 0.342 ± 0.031 |
| Heat | 4-24 | interpolated ±24/168/720 h | 93.17 % ± 0.04 % | 79,649 | 0.850 ± 0.075 | 0.465 ± 0.048 |
| Heat | 4-24 | random draw | 0.06 % ± 0.03 % | 47 | 8.116 ± 7.619 | 8.548 ± 4.100 |
| Heat | 4-24 | −1 (deleted) | 0.00 % ± 0.00 % | 0 | 1.177 ± 0.257 (whole group) | – |
| Heat | >24 | interpolated ±1 h | 0.75 % ± 0.73 % | 308 | 0.898 ± 0.147 | 0.370 ± 0.084 |
| Heat | >24 | interpolated ±24/168/720 h | 43.43 % ± 13.16 % | 22,020 | 1.317 ± 0.225 | 1.588 ± 0.427 |
| Heat | >24 | random draw | 55.62 % ± 13.80 % | 32,466 | 1.524 ± 1.779 | 4.441 ± 1.684 |
| Heat | >24 | −1 (deleted) | 0.20 % ± 0.33 % | 0 | 2.092 ± 2.050 (whole group) | – |
| Heat | all | interpolated ±1 h | 15.21 % ± 2.61 % | 25,169 | 1.062 ± 0.067 | 0.348 ± 0.022 |
| Heat | all | interpolated ±24/168/720 h | 65.07 % ± 5.56 % | 107,660 | 0.964 ± 0.084 | 0.715 ± 0.133 |
| Heat | all | random draw | 19.65 % ± 8.00 % | 32,520 | 1.534 ± 1.791 | 4.453 ± 1.694 |
| Heat | all | −1 (deleted) | 0.08 % ± 0.12 % | 0 | 1.541 ± 1.642 (whole group) | – |

**Coverage at 8 %** (share of injected cells filled; mean ± s.d. over seeds; `test_pooled_coverage.csv`):

| Variable | C-lin | C-snaive | C-HEEW | C-HEEW by bin 1 / 2–3 / 4–24 / > 24 h |
|---|---|---|---|---|
| Electricity | 0.0355 ± 0.0031 | 1.0000 ± 0.0000 | 0.9990 ± 0.0004 | 1.0000 / 0.9997 / 0.9996 / 0.9982 |
| PV | 0.1999 ± 0.0124 | 1.0000 ± 0.0000 | 1.0000 ± 0.0001 | 1.0000 / 1.0000 / 0.9999 / 1.0000 |
| Cooling | 0.0924 ± 0.0033 | 1.0000 ± 0.0000 | 0.9993 ± 0.0002 | 0.9999 / 0.9997 / 0.9997 / 0.9984 |
| Heat | 0.1515 ± 0.0266 | 1.0000 ± 0.0000 | 0.9992 ± 0.0012 | 1.0000 / 1.0000 / 1.0000 / 0.9980 |

**VRR** (D31; share of reference cells deleted or replaced; mean ± s.d. over seeds; 2014–2022; `test_pooled_vrr.csv`). C0, C-lin and C-snaive: 0 in every run. C-HEEW's code-3 VRR on HEEW is close to circular (D36).

| Variable | Rate | C-HEEW total | C-HEEW M = 1 | C-HEEW code 3 | C-BDG2 total | C-BDG2 M = 1 | C-BDG2 code 3 |
|---|---|---|---|---|---|---|---|
| Electricity | 0.5 % | 0.140 % ± 0.001 % | 0.000 % ± 0.000 % | 99.68 % ± 0.31 % | 0.382 % ± 0.010 % | 0.334 % ± 0.010 % | 34.61 % ± 0.02 % |
| Electricity | 2 % | 0.137 % ± 0.007 % | 0.000 % ± 0.000 % | 96.92 % ± 4.73 % | 0.379 % ± 0.006 % | 0.331 % ± 0.006 % | 34.42 % ± 0.18 % |
| Electricity | 8 % | 0.123 % ± 0.009 % | 0.002 % ± 0.001 % | 84.00 % ± 6.30 % | 0.382 % ± 0.006 % | 0.333 % ± 0.006 % | 33.92 % ± 0.07 % |
| PV | 0.5 % | 0.432 % ± 0.001 % | 0.000 % ± 0.001 % | 99.67 % ± 0.07 % | 1.522 % ± 0.202 % | 1.455 % ± 0.203 % | 17.05 % ± 0.00 % |
| PV | 2 % | 0.429 % ± 0.002 % | 0.001 % ± 0.001 % | 98.11 % ± 0.22 % | 1.503 % ± 0.146 % | 1.435 % ± 0.147 % | 16.97 % ± 0.00 % |
| PV | 8 % | 0.414 % ± 0.004 % | 0.003 % ± 0.003 % | 91.43 % ± 0.16 % | 1.503 % ± 0.096 % | 1.434 % ± 0.096 % | 16.68 % ± 0.00 % |
| Cooling | 0.5 % | 0.644 % ± 0.001 % | 0.002 % ± 0.001 % | 99.66 % ± 0.20 % | 0.612 % ± 0.003 % | 0.358 % ± 0.003 % | 39.74 % ± 0.03 % |
| Cooling | 2 % | 0.650 % ± 0.005 % | 0.008 % ± 0.004 % | 98.66 % ± 0.42 % | 0.610 % ± 0.003 % | 0.355 % ± 0.003 % | 39.59 % ± 0.04 % |
| Cooling | 8 % | 0.676 % ± 0.011 % | 0.040 % ± 0.010 % | 93.99 % ± 0.67 % | 0.600 % ± 0.003 % | 0.338 % ± 0.003 % | 39.00 % ± 0.05 % |
| Heat | 0.5 % | 1.569 % ± 0.021 % | 0.001 % ± 0.003 % | 99.58 % ± 1.32 % | 1.153 % ± 0.003 % | 0.672 % ± 0.004 % | 31.20 % ± 0.04 % |
| Heat | 2 % | 1.544 % ± 0.077 % | 0.001 % ± 0.003 % | 97.13 % ± 4.78 % | 1.156 % ± 0.008 % | 0.675 % ± 0.008 % | 30.99 % ± 0.06 % |
| Heat | 8 % | 1.372 % ± 0.103 % | 0.021 % ± 0.058 % | 82.02 % ± 4.44 % | 1.150 % ± 0.016 % | 0.665 % ± 0.016 % | 30.10 % ± 0.14 % |

**Fill error by hard-case tag at 8 %** (all cells; FE mean ± s.d. over seeds; `test_pooled_fill_error_by_tag.csv`):

| Variable | Tag | Gaps per seed | A: C-lin | A: C-snaive | A: C-HEEW | B: C-snaive | B: C-HEEW |
|---|---|---|---|---|---|---|---|
| Electricity | peak | 9,508 | 0.911 ± 0.320 | 1.348 ± 0.212 | 0.924 ± 0.077 | 1.287 ± 0.072 | 1.183 ± 0.026 |
| Electricity | holiday | 818 | 0.498 ± 0.234 | 1.919 ± 0.845 | 0.773 ± 0.361 | 1.588 ± 0.289 | 1.929 ± 0.090 |
| Electricity | season edge | 7,840 | 0.538 ± 0.110 | 1.080 ± 0.141 | 0.572 ± 0.026 | 1.342 ± 0.064 | 1.249 ± 0.058 |
| PV | peak | 5,920 | 1.737 ± 0.169 | 2.667 ± 0.381 | 1.541 ± 0.189 | 1.329 ± 0.088 | 0.904 ± 0.078 |
| PV | holiday | 912 | 0.707 ± 0.250 | 0.754 ± 0.354 | 0.594 ± 0.266 | 0.906 ± 0.294 | 0.763 ± 0.325 |
| PV | season edge | 10,716 | 0.739 ± 0.076 | 1.006 ± 0.117 | 0.658 ± 0.078 | 1.022 ± 0.122 | 0.695 ± 0.052 |
| Cooling | peak | 15,359 | 0.267 ± 0.022 | 0.796 ± 0.058 | 0.362 ± 0.022 | 0.896 ± 0.022 | 0.690 ± 0.047 |
| Cooling | holiday | 1,586 | 0.280 ± 0.055 | 1.038 ± 0.140 | 0.463 ± 0.049 | 0.907 ± 0.103 | 1.003 ± 0.214 |
| Cooling | season edge | 16,361 | 0.296 ± 0.008 | 1.060 ± 0.048 | 0.399 ± 0.009 | 0.992 ± 0.036 | 0.681 ± 0.066 |
| Heat | peak | 13,380 | 0.202 ± 0.021 | 0.768 ± 0.066 | 0.253 ± 0.025 | 0.926 ± 0.097 | 1.442 ± 0.464 |
| Heat | holiday | 759 | 0.357 ± 0.093 | 1.370 ± 0.350 | 0.412 ± 0.043 | 1.397 ± 0.891 | 3.235 ± 0.653 |
| Heat | season edge | 9,075 | 0.428 ± 0.025 | 1.303 ± 0.101 | 0.469 ± 0.025 | 1.188 ± 0.155 | 1.207 ± 0.428 |

**Holiday tag with targeted placement** (D33; FE mean ± s.d. over seeds, all cells):

| Variable | Rate | Holiday gaps per seed | A: C-lin | A: C-snaive | A: C-HEEW | B: C-snaive | B: C-HEEW |
|---|---|---|---|---|---|---|---|
| Cooling | 0.5 % | 104 | 0.181 ± 0.087 | 0.934 ± 0.525 | 0.278 ± 0.099 | 1.218 ± 0.578 | 1.402 ± 0.926 |
| Electricity | 0.5 % | 61 | 0.558 ± 0.561 | 1.650 ± 0.622 | 0.803 ± 0.693 | 1.272 ± 0.353 | 2.000 ± 0.400 |
| Heat | 0.5 % | 53 | 0.457 ± 0.226 | 1.904 ± 1.706 | 0.485 ± 0.267 | 2.046 ± 1.573 | 3.642 ± 1.596 |
| PV | 0.5 % | 74 | 1.116 ± 0.916 | 1.388 ± 1.915 | 1.093 ± 1.026 | 1.307 ± 1.131 | 0.785 ± 0.649 |

### NB3 test seeds — post-hoc reporting (D39; NB3 settings unchanged, D37)

Source: `tools/nb3_posthoc.py` (2026-12-06; 14 of 14 checks true; reads the saved `test_*` files and NB1's per-cell labels; no mask re-drawn). **Post-hoc reporting.**

**1. Holm-adjusted p-values** (`posthoc_wilcoxon_holm.csv`: every test-seed Wilcoxon with p and p_holm side by side). Family = comparison × rate × result, across variables, bins (including the pooled bin) and cell subsets; FE-mean and FE-median tests are separate families; tests with p = NaN (all differences 0) are not counted. With 10 seeds the smallest possible two-sided p is 2/1024 = 0.00195, so a family of m tests cannot reach Holm-adjusted p < 0.05 when m ≥ 26.

| Family (comparison, rate, result) | Statistic | Tests | Raw p < 0.05 | Holm p < 0.05 | Smallest Holm p |
|---|---|---|---|---|---|
| C-HEEW vs C-snaive, 0.5 %, A | FE mean | 27 | 27 | 0 | 0.053 |
| C-HEEW vs C-snaive, 0.5 %, A | FE median | 27 | 20 | 0 | 0.053 |
| C-HEEW vs C-snaive, 2 %, A | FE mean | 27 | 27 | 0 | 0.053 |
| C-HEEW vs C-snaive, 2 %, A | FE median | 27 | 22 | 0 | 0.053 |
| C-HEEW vs C-snaive, 8 %, A | FE mean | 27 | 27 | 0 | 0.053 |
| C-HEEW vs C-snaive, 8 %, A | FE median | 27 | 25 | 0 | 0.053 |
| C-HEEW vs C-snaive, 0.5 %, B | FE mean | 45 | 41 | 0 | 0.088 |
| C-HEEW vs C-snaive, 0.5 %, B | FE median | 45 | 32 | 0 | 0.088 |
| C-HEEW vs C-snaive, 2 %, B | FE mean | 45 | 38 | 0 | 0.088 |
| C-HEEW vs C-snaive, 2 %, B | FE median | 44 | 37 | 0 | 0.086 |
| C-HEEW vs C-snaive, 8 %, B | FE mean | 45 | 43 | 0 | 0.088 |
| C-HEEW vs C-snaive, 8 %, B | FE median | 44 | 42 | 0 | 0.086 |
| C-HEEW vs C-lin, 0.5 %, A | FE mean | 27 | 16 | 0 | 0.053 |
| C-HEEW vs C-lin, 0.5 %, A | FE median | 26 | 17 | 0 | 0.051 |
| C-HEEW vs C-lin, 2 %, A | FE mean | 27 | 23 | 0 | 0.053 |
| C-HEEW vs C-lin, 2 %, A | FE median | 26 | 19 | 0 | 0.051 |
| C-HEEW vs C-lin, 8 %, A | FE mean | 27 | 25 | 0 | 0.053 |
| C-HEEW vs C-lin, 8 %, A | FE median | 24 | 20 | 18 | 0.047 |

Every test with Holm p < 0.05 (18) is in the family C-HEEW vs C-lin, 8 %, result A, FE median (24 tests with a p; floor 24 × 0.00195 = 0.047). Rows: Cooling all cells, 2–3 h (C-HEEW higher, 0/10); Cooling all cells, 1–3 h pooled (C-HEEW higher, 0/10); Cooling truth > 0, 2–3 h (C-HEEW higher, 0/10); Cooling truth > 0, 1–3 h pooled (C-HEEW higher, 0/10); Electricity all cells, 2–3 h (C-HEEW higher, 0/10); Electricity all cells, 1–3 h pooled (C-HEEW higher, 0/10); Electricity truth > 0, 2–3 h (C-HEEW higher, 0/10); Electricity truth > 0, 1–3 h pooled (C-HEEW higher, 0/10); Heat all cells, 2–3 h (C-HEEW higher, 0/10); Heat truth > 0, 2–3 h (C-HEEW higher, 0/10); Heat truth > 0, 1–3 h pooled (C-HEEW higher, 0/10); PV all cells, 1 h (C-HEEW lower, 10/10); PV all cells, 2–3 h (C-HEEW lower, 10/10); PV all cells, 1–3 h pooled (C-HEEW lower, 10/10); PV daytime, 2–3 h (C-HEEW lower, 10/10); PV daytime, 1–3 h pooled (C-HEEW lower, 10/10); PV truth > 0, 2–3 h (C-HEEW lower, 10/10); PV truth > 0, 1–3 h pooled (C-HEEW lower, 10/10).

**2. Counterfactual decomposition of result B** (all cells; FE mean ± s.d. over seeds 0–9; `posthoc_decomposition_pooled.csv`, per seed in `posthoc_decomposition.csv`). C-HEEW* = C-HEEW with its random-draw cells replaced by C-snaive's values on the same cells; C-HEEW** = with its ±24/168/720 h interpolated cells replaced; C-HEEW*** = both replaced. Share closed = (C-HEEW − C-HEEW*) / (C-HEEW − C-snaive), from the seed means; the group contributions add up exactly to the gap (the remainder is the ±1 h group). Exact: the per-seed FE of C-HEEW and C-snaive are rebuilt from the method groups to < 1e-9.

| Variable | Bin | Rate | C-snaive | C-HEEW | C-HEEW* (random draw replaced) | Share closed | C-HEEW** (±24/168/720 h replaced) | Share closed | C-HEEW*** (both) | Share closed | Random-draw cells | Seeds with C-HEEW > C-snaive |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Electricity | > 24 h | 0.5 % | 1.177 ± 0.187 | 1.585 ± 0.288 | 1.263 ± 0.124 | 79 % | 1.496 ± 0.267 | 22 % | – | – | 14.8 % ± 8.0 % | 10/10 |
| Electricity | > 24 h | 2 % | 1.362 ± 0.351 | 1.612 ± 0.212 | 1.296 ± 0.150 | 126 % | 1.674 ± 0.354 | -25 % | – | – | 14.6 % ± 3.5 % | 8/10 |
| Electricity | > 24 h | 8 % | 1.337 ± 0.135 | 1.464 ± 0.049 | 1.267 ± 0.054 | 155 % | 1.529 ± 0.101 | -51 % | – | – | 9.6 % ± 1.7 % | 8/10 |
| Heat | > 24 h | 0.5 % | 1.965 ± 1.270 | 3.560 ± 1.383 | 2.037 ± 1.068 | 95 % | 3.485 ± 1.404 | 5 % | 1.962 ± 1.266 | 100 % | 63.3 % ± 4.7 % | 10/10 |
| Heat | > 24 h | 2 % | 1.600 ± 0.928 | 3.368 ± 0.778 | 1.644 ± 0.641 | 98 % | 3.321 ± 0.836 | 3 % | 1.597 ± 0.924 | 100 % | 62.2 % ± 9.9 % | 9/10 |
| Heat | > 24 h | 8 % | 1.221 ± 0.445 | 2.958 ± 0.621 | 1.301 ± 0.301 | 95 % | 2.874 ± 0.514 | 5 % | 1.217 ± 0.442 | 100 % | 55.7 % ± 13.9 % | 9/10 |
| Heat | all bins | 0.5 % | 1.451 ± 0.446 | 2.348 ± 1.033 | 1.346 ± 0.581 | 112 % | 2.390 ± 0.809 | -5 % | 1.388 ± 0.442 | 107 % | 39.8 % ± 12.3 % | 8/10 |
| Heat | all bins | 2 % | 1.228 ± 0.311 | 2.134 ± 0.699 | 1.084 ± 0.363 | 116 % | 2.205 ± 0.600 | -8 % | 1.155 ± 0.323 | 108 % | 38.3 % ± 12.9 % | 9/10 |
| Heat | all bins | 8 % | 0.991 ± 0.083 | 1.304 ± 0.401 | 0.719 ± 0.126 | 187 % | 1.468 ± 0.350 | -53 % | 0.883 ± 0.086 | 135 % | 19.7 % ± 8.0 % | 8/10 |

A share above 100 % means C-HEEW* is below C-snaive; a negative share means that group's C-HEEW fills are better than C-snaive's on the same cells.

**3. Random-draw share: real HEEW fills vs the injection** (`posthoc_random_draw_share.csv`). Real: building columns, published codes 1–3 (NB1 per-cell TCCA labels); a real gap is a contiguous run of codes 1–3 in one column; bin = the run's length. Injection: 8 %, test seeds, buildings with an NB3 scale, share of the injected cells (mean ± s.d. over seeds; −1 cells ≤ 0.2 % of the denominator). Cell share = the bin's share of the variable's filled (real) or injected cells.

| Variable | Bin | Real: random-draw share | Real: cell share | Injection 8 %: random-draw share | Injection 8 %: cell share |
|---|---|---|---|---|---|
| Electricity | 1 | 1.07 % (1,496 cells) | 3.0 % | 0.00 % ± 0.00 % | 1.8 % |
| Electricity | 2-3 | 10.32 % (3,420 cells) | 6.8 % | 0.24 % ± 0.38 % | 1.8 % |
| Electricity | 4-24 | 42.35 % (26,369 cells) | 52.8 % | 0.20 % ± 0.03 % | 56.4 % |
| Electricity | >24 | 66.39 % (18,647 cells) | 37.3 % | 9.56 % ± 1.70 % | 40.0 % |
| Electricity | all bins | 47.90 % (49,932 cells) | 100.0 % | 3.95 % ± 0.75 % | 100.0 % |
| PV | 1 | 0.00 % (673 cells) | 4.1 % | 0.01 % ± 0.00 % | 10.2 % |
| PV | 2-3 | 11.65 % (1,596 cells) | 9.8 % | 0.16 % ± 0.24 % | 9.8 % |
| PV | 4-24 | 42.41 % (13,168 cells) | 81.1 % | 0.23 % ± 0.26 % | 71.9 % |
| PV | >24 | 26.93 % (791 cells) | 4.9 % | 0.21 % ± 0.17 % | 8.1 % |
| PV | all bins | 36.87 % (16,228 cells) | 100.0 % | 0.20 % ± 0.17 % | 100.0 % |
| Cooling | 1 | 7.90 % (3,836 cells) | 4.7 % | 0.01 % ± 0.01 % | 3.1 % |
| Cooling | 2-3 | 22.20 % (6,509 cells) | 8.0 % | 0.10 % ± 0.03 % | 6.1 % |
| Cooling | 4-24 | 38.57 % (47,847 cells) | 59.0 % | 0.16 % ± 0.02 % | 54.2 % |
| Cooling | >24 | 42.83 % (22,876 cells) | 28.2 % | 4.45 % ± 2.09 % | 36.6 % |
| Cooling | all bins | 37.01 % (81,068 cells) | 100.0 % | 1.74 % ± 0.84 % | 100.0 % |
| Heat | 1 | 0.03 % (3,273 cells) | 5.7 % | 0.02 % ± 0.04 % | 8.0 % |
| Heat | 2-3 | 8.02 % (4,501 cells) | 7.8 % | 0.04 % ± 0.03 % | 7.1 % |
| Heat | 4-24 | 31.09 % (33,601 cells) | 58.0 % | 0.06 % ± 0.03 % | 51.7 % |
| Heat | >24 | 62.10 % (16,522 cells) | 28.5 % | 55.62 % ± 13.80 % | 33.2 % |
| Heat | all bins | 36.39 % (57,897 cells) | 100.0 % | 19.65 % ± 8.00 % | 100.0 % |

Counts for the candidate explanations (`posthoc_random_draw_checks.csv`; real fills unless stated):

| Count | Electricity | PV | Cooling | Heat |
|---|---|---|---|---|
| Filled cells in runs > 720 h (real) | 24.5 % | 0.0 % | 6.8 % | 12.4 % |
| Injected cells (8 %) in events > 720 h | 7.3 % | 0.0 % | 2.7 % | 28.7 % |
| Random-draw cells: t + 720 h in the same run (gap ≥ 720 h ahead) | 36.3 % | 0.0 % | 18.7 % | 16.9 % |
| Random-draw cells: t + 720 h another removed or missing cell | 58.5 % | 100.0 % | 77.2 % | 70.1 % |
| Random-draw cells: t + 720 h beyond the series end | 5.0 % | 0.0 % | 1.3 % | 7.1 % |
| Random-draw cells: t − 720 h before the series start | 0.2 % | 0.0 % | 2.8 % | 6.0 % |
| Random-draw cells that are code 3 | 12.5 % | 100.0 % | 43.1 % | 92.9 % |
| θ = 0 columns | 0 | 0 | 13 | 25 |
| Random-draw cells in θ = 0 columns | 0.0 % | 0.0 % | 11.5 % | 0.0 % |
| Random-draw cells (codes 1–3) | 23,915 | 5,983 | 30,001 | 21,069 |

Random-draw share by code (all bins; cells): Electricity code 1 24.6 % (6,100), code 2 67.6 % (28,734), code 3 19.8 % (15,098); PV code 1 0.0 % (1,072), code 2 0.0 % (13), code 3 39.5 % (15,143); Cooling code 1 31.1 % (4,795), code 2 48.4 % (32,186), code 3 29.3 % (44,087); Heat code 1 47.0 % (3,205), code 2 0.0 % (2), code 3 35.8 % (54,690).

## VRR reference cells on HEEW (D31)

Source: `results/evaluation_sets/vrr_reference_counts.csv` (`tools/evaluation_sets.py`, 2026-12-05). Reference cells =
M = 1 or code 3, minus R5 cells, minus G/B/C hours (before injection).

| Variable | All years: reference cells (M = 1 / code 3) | 2014–2017: reference cells (M = 1 / code 3) |
|---|---|---|
| Electricity | 10,808,805 (10,793,710 / 15,095) | 4,711,731 (4,703,842 / 7,889) |
| PV | 3,504,903 (3,489,761 / 15,142) | 1,570,743 (1,564,773 / 5,970) |
| Cooling | 6,861,806 (6,817,722 / 44,084) | 2,895,340 (2,876,164 / 19,176) |
| Heat | 3,484,322 (3,429,639 / 54,683) | 1,517,306 (1,500,236 / 17,070) |

## NB4 — smoke test, development fold (D38 proposed; F33)

Source: `results/nb4_forecast/` (`notebooks/NB4_smoke.ipynb`, executed 2026-12-06; diagnostics
`tools/nb4_smoke_diag.py` → `smoke_diagnostics.json`). LightGBM 4.6.0, Electricity, building level, h = 1,
training versions V0 and V1. Train 2014–2016; early stopping and selection on each version's own 2017 targets; scores
on 2017 with the guide's scale (Eq. 7; E^rep and E^del against raw values for both versions, D34). **Not
out-of-sample:** 2017 is the selection year. No test year (2018–2022) used (`test_folds_used` empty; 6 checks true).

**Scope.** 139 buildings in both versions' scope; out: BN018, BN043, BN068, BN075, BN122, BN123, BN124, BN142
(no target or own scale in 2014–2016, or no scoring scale).

**Selected configuration** (both versions): 9 (learning rate 0.0337, 127 leaves, min_data_in_leaf 50, feature
fraction 0.60, bagging fraction 0.86, lambda_l2 0.0017, L1 loss); own-scale MASE on own 2017 targets 0.4016 (V0),
0.4023 (V1).

MASE on 2017, mean ± s.d. over seeds 0–4. Median = mean over seeds of the median over buildings. Pooled = cell-pooled
scaled MAE (the primary value for the sparse E^rep and E^del, D38 item 9).

| Set (truth) | Buildings | Cells | V0 series mean | V1 series mean | V0 median | V1 median | V0 pooled | V1 pooled |
|---|---|---|---|---|---|---|---|---|
| E^all (published) | 139 | 1,217,640 | 0.4124 ± 0.0007 | 0.6186 ± 0.0006 | 0.3932 | 0.3937 | 0.4124 ± 0.0007 | 0.6186 ± 0.0006 |
| E^meas (raw) | 139 | 1,209,881 | 0.4084 ± 0.0008 | 0.4188 ± 0.0002 | 0.3910 | 0.3874 | 0.4075 ± 0.0008 | 0.4168 ± 0.0002 |
| E^rep (raw) | 7 | 1,572 | 71.24 ± 0.19 | 22.65 ± 0.21 | 20.33 | 7.56 | 167.56 ± 0.04 | 44.10 ± 0.42 |
| E^del (raw) | 0 | 0 | — | — | — | — | — | — |

E^del: 2017 has one code-4 cell, in a building without a scoring scale, so no E^del score on the development fold.

**Diagnostics (seed 0; `smoke_diagnostics.json`).**

| Set | V0 | V1 | V0 without BN139 | V1 without BN139 | Buildings with V1 < V0 |
|---|---|---|---|---|---|
| E^all (published) | 0.4127 | 0.6184 | 0.4115 | 0.4292 | 76 of 139 |
| E^meas (raw) | 0.4088 | 0.4186 | 0.4079 | 0.4036 | 91 of 139 |
| E^rep (raw) | 71.0419 | 22.6580 | 16.4095 | 8.7861 | 7 of 7 |

- BN139 carries 91.5 % of the per-building V1 − V0 sum on E^all (28.59); its E^all MASE is 0.584 (V0) and 26.729
  (V1).
- BN139 in 2017: 635 code-3 (E^rep) cells; raw value / scoring scale 46.9–663.7 (median 388.0); all are V1 and V2
  targets (V1 masks only v = 0, code 4 and Z; E^rep excludes R5 cells, and R5 flags 0 of BN139's 2017 cells).
  2,737 of its 8,119 E^meas cells in 2017 lie within 24 h after one of them.

**Runtime and search** (8 threads; seed 0 of the selected configuration is the search fit).

| Version | Search, 20 configurations (s) | Per configuration (s) | Refits, seeds 1–4 (s; total) | Configurations at ≥ 2,900 of 3,000 rounds | Selected: best iteration, seeds 0–4 | Own-target MASE range in the search |
|---|---|---|---|---|---|---|
| V0 | 6,562.4 | 69.9–496.3 | 480.3–494.0 (1,953.9) | 17 of 20 | 2,999–3,000 | 0.4016–0.4355 |
| V1 | 6,818.4 | 63.8–512.6 | 481.4–489.0 (1,936.6) | 16 of 20 | 3,000 | 0.4023–0.4404 |

Whole notebook: 23,525 s (6.5 h). Dataset binning 1.4 s (V0) and 1.2 s (V1). The remaining 6,254 s (both versions)
is mostly the 2017 predictions and scoring, outside the per-fit timer. Of the configurations with a learning rate
≥ 0.08, 6 of 9 (V0) and 5 of 9 (V1) also ran ≥ 2,900 rounds. The NB3 post-hoc script (about 25 s) ran during the
search.

## Gross-fault candidates: rules A and B, and BN139 (F33, F34; analysis only, no version changed)

Source: `results/gross_faults/` (`tools/gross_fault_rules.py`, 2026-12-06; 14 checks true). Raw valid
building cells (v = 1), 2014–2022, all 147 buildings. **A:** reading > its community's raw measured total at the same
hour (total valid and > 0); decision variables Electricity and PV, Cooling and Heat for information (F07). **B:**
reading > median + k·IQR of the building's positive valid raw readings, k = 20, 50. Code 3 = valid raw readings TCCA
replaced; R5 = the current rule (sentinels ≥ 1e7 and > 10 × the column's p99.9).

| Variable | Rule | Cells | Buildings | Code 3 (share of all code 3) | Code 0 | Code 4 | R5 |
|---|---|---|---|---|---|---|---|
| Electricity | A (part > whole) | 62 | 12 | 0 (0.0 %) | 62 | 0 | 0 |
| Electricity | B, k = 20 | 5,084 | 3 | 5,077 (33.6 %) | 7 | 0 | 1 |
| Electricity | B, k = 50 | 4,418 | 2 | 4,418 (29.3 %) | 0 | 0 | 1 |
| Electricity | B20 not A | 5,084 | 3 | 5,077 (33.6 %) | 7 | 0 | 1 |
| Electricity | B50 not A | 4,418 | 2 | 4,418 (29.3 %) | 0 | 0 | 1 |
| Electricity | A and B20 | 0 | 0 | 0 (0.0 %) | 0 | 0 | 0 |
| PV | A (part > whole) | 5,949 | 8 | 146 (1.0 %) | 5,803 | 0 | 0 |
| PV | B, k = 20 | 1 | 1 | 1 (0.0 %) | 0 | 0 | 0 |
| PV | B, k = 50 | 0 | 0 | 0 (0.0 %) | 0 | 0 | 0 |
| PV | B20 not A | 1 | 1 | 1 (0.0 %) | 0 | 0 | 0 |
| PV | B50 not A | 0 | 0 | 0 (0.0 %) | 0 | 0 | 0 |
| PV | A and B20 | 0 | 0 | 0 (0.0 %) | 0 | 0 | 0 |
| Cooling | A (part > whole) (information) | 36,447 | 22 | 121 (0.3 %) | 36,326 | 0 | 0 |
| Cooling | B, k = 20 | 924 | 11 | 849 (1.9 %) | 0 | 75 | 0 |
| Cooling | B, k = 50 | 279 | 4 | 261 (0.6 %) | 0 | 18 | 0 |
| Cooling | B20 not A | 816 | 11 | 741 (1.7 %) | 0 | 75 | 0 |
| Cooling | B50 not A | 182 | 4 | 164 (0.4 %) | 0 | 18 | 0 |
| Cooling | A and B20 (information) | 108 | 1 | 108 (0.2 %) | 0 | 0 | 0 |
| Heat | A (part > whole) (information) | 539 | 10 | 0 (0.0 %) | 539 | 0 | 0 |
| Heat | B, k = 20 | 3,401 | 9 | 168 (0.3 %) | 0 | 3,233 | 5 |
| Heat | B, k = 50 | 3,294 | 5 | 64 (0.1 %) | 0 | 3,230 | 5 |
| Heat | B20 not A | 3,401 | 9 | 168 (0.3 %) | 0 | 3,233 | 5 |
| Heat | B50 not A | 3,294 | 5 | 64 (0.1 %) | 0 | 3,230 | 5 |
| Heat | A and B20 (information) | 0 | 0 | 0 (0.0 %) | 0 | 0 | 0 |

All code-3 cells: Electricity 15,098, PV 15,143, Cooling 44,087, Heat 54,690. Current R5 cells (all / on valid
readings): Electricity 2 / 1 (the other is a sentinel), PV 0, Cooling 0, Heat 5 / 5.

**Buildings with most flags** (up to 10; `rule_top_buildings.csv`):

| Variable | Rule | Buildings (cells; code 3; years) |
|---|---|---|
| Electricity | A (part > whole) | BN147 44 (code 3: 0; 2015-2022); BN138 4 (code 3: 0; 2017-2020); BN145 3 (code 3: 0; 2017-2019); BN137 2 (code 3: 0; 2017-2019); BN141 2 (code 3: 0; 2017-2019); BN012 1 (code 3: 0; 2019-2019); BN029 1 (code 3: 0; 2019-2019); BN031 1 (code 3: 0; 2019-2019); BN049 1 (code 3: 0; 2014-2014); BN140 1 (code 3: 0; 2019-2019) |
| Electricity | B, k = 20 | BN139 4,955 (code 3: 4,955; 2014-2022); BN121 128 (code 3: 121; 2014-2015); BN078 1 (code 3: 1; 2022-2022) |
| Electricity | B, k = 50 | BN139 4,417 (code 3: 4,417; 2014-2022); BN078 1 (code 3: 1; 2022-2022) |
| PV | A (part > whole) | BN002 5,223 (code 3: 0; 2014-2022); BN032 306 (code 3: 0; 2014-2022); BN144 282 (code 3: 146; 2014-2022); BN064 61 (code 3: 0; 2014-2022); BN041 29 (code 3: 0; 2015-2015); BN063 26 (code 3: 0; 2020-2020); BN054 21 (code 3: 0; 2020-2020); BN070 1 (code 3: 0; 2019-2019) |
| PV | B, k = 20 | BN144 1 (code 3: 1; 2015-2015) |
| Cooling | A (part > whole) | BN001 14,958 (code 3: 0; 2016-2022); BN147 6,383 (code 3: 1; 2014-2022); BN034 6,148 (code 3: 112; 2015-2022); BN002 2,443 (code 3: 0; 2014-2022); BN010 2,281 (code 3: 0; 2014-2022); BN020 2,072 (code 3: 0; 2014-2019); BN032 1,410 (code 3: 0; 2014-2018); BN144 388 (code 3: 0; 2014-2022); BN029 128 (code 3: 0; 2014-2020); BN146 122 (code 3: 0; 2014-2020) |
| Cooling | B, k = 20 | BN093 273 (code 3: 273; 2016-2021); BN146 244 (code 3: 244; 2016-2016); BN034 194 (code 3: 194; 2015-2015); BN050 74 (code 3: 0; 2014-2015); BN060 56 (code 3: 56; 2022-2022); BN062 54 (code 3: 54; 2020-2021); BN143 15 (code 3: 15; 2015-2016); BN084 8 (code 3: 8; 2016-2017); BN058 4 (code 3: 4; 2015-2016); BN057 1 (code 3: 1; 2019-2019) |
| Cooling | B, k = 50 | BN034 176 (code 3: 176; 2015-2015); BN093 84 (code 3: 84; 2016-2021); BN050 18 (code 3: 0; 2014-2015); BN084 1 (code 3: 1; 2017-2017) |
| Heat | A (part > whole) | BN080 366 (code 3: 0; 2022-2022); BN079 149 (code 3: 0; 2022-2022); BN115 17 (code 3: 0; 2022-2022); BN040 1 (code 3: 0; 2022-2022); BN059 1 (code 3: 0; 2022-2022); BN071 1 (code 3: 0; 2022-2022); BN100 1 (code 3: 0; 2022-2022); BN101 1 (code 3: 0; 2022-2022); BN102 1 (code 3: 0; 2022-2022); BN104 1 (code 3: 0; 2022-2022) |
| Heat | B, k = 20 | BN074 2,509 (code 3: 0; 2014-2022); BN147 721 (code 3: 0; 2014-2022); BN045 78 (code 3: 78; 2017-2022); BN100 55 (code 3: 55; 2020-2022); BN118 18 (code 3: 18; 2018-2018); BN078 6 (code 3: 6; 2021-2021); BN080 6 (code 3: 6; 2018-2022); BN085 5 (code 3: 5; 2015-2015); BN088 3 (code 3: 0; 2018-2018) |
| Heat | B, k = 50 | BN074 2,509 (code 3: 0; 2014-2022); BN147 721 (code 3: 0; 2014-2022); BN045 55 (code 3: 55; 2017-2018); BN078 6 (code 3: 6; 2021-2021); BN085 3 (code 3: 3; 2015-2015) |

**What rule A catches** (`rule_a_character.csv`). Ratio = building reading / community total. "Usual" = the median of
the valid > 0 totals at the same hour of day on the 14 days before and after.

| Variable | Cells | Ratio, median | Ratio, p90 | Ratio ≤ 1.05 | Total / usual, median | Total < half of usual |
|---|---|---|---|---|---|---|
| Electricity | 62 | 1.451 | 2.69 | 12.9 % | 0.37 | 93.5 % |
| PV | 5,949 | 1.001 | 1.03 | 93.5 % | 0.98 | 8.6 % |
| Cooling (information) | 36,447 | 1.324 | 5.71 | 20.2 % | 0.89 | 19.9 % |
| Heat (information) | 539 | 1.200 | 1.50 | 13.2 % | 0.84 | 9.3 % |

**Rule B and columns with IQR = 0** (`rule_b_iqr0.csv`): when a column's positive readings have IQR = 0, the threshold
equals the median.

| Variable | Columns with IQR = 0 | B20 cells from them | B50 cells from them |
|---|---|---|---|
| Electricity | 0 | 0 of 5,084 | 0 of 4,418 |
| PV | 0 | 0 of 1 | 0 of 0 |
| Cooling | 1 | 0 of 924 | 0 of 279 |
| Heat | 2 | 3,230 of 3,401 | 3,230 of 3,294 |

Heat: the two columns are BN074 and BN147 (median of positive readings 0.01); their flagged cells are code 4 (deleted
by HEEW).

**BN139 Electricity** (`bn139_summary.json`, `bn139_code3_cells.csv.gz`, Fig S-bn139):
- Positive readings: median 1.24 kW (Q25–Q75 0.86–1.86 kW, p99.9 169.9 kW). TCCA θ = 9.3 kW (5 × Q75); R5 threshold
  1,699 kW; rule B thresholds 21.24 kW (k = 20) and 51.24 kW (k = 50).
- Code-3 cells: 5,151 (2014: 458, 2015: 453, 2016: 491, 2017: 635, 2018: 640, 2019: 669, 2020: 235, 2021: 515, 2022: 1055), in 1,241 runs of
  1–8 h (1 h: 31, 2 h: 208, 3 h: 238, 4 h: 223, 5 h: 233, 6 h: 224, 7 h: 83, 8 h: 1).
- Raw value at code-3 cells: 9.31–179.31 kW (median 128.51 kW); published value there: 0.09–8.755 kW (median
  1.35 kW). Median of the other valid readings: 1.17 kW.
- CN04 raw measured total at those hours (valid and > 0: 5,091 hours): 240.24–4,395.28 kW (median 1,364.25 kW).
  BN139 above the CN04 total: 0 hours. BN139 / CN04 at those hours, median 8.2 %.
- Rule flags on BN139: A 0, B20 4,955 (all code 3), B50 4,417 (all code 3).
- Steps at the start and end of the code-3 runs (both hours valid; "usual" = CN04's mean change at the same hour of day
  over hours outside the runs):

| | Runs | BN139 step (kW) | CN04 step (kW) | CN04 usual step, same hours (kW) | CN04 step beyond usual (kW) | r (BN139 vs CN04 step) | Most frequent hours |
|---|---|---|---|---|---|---|---|
| Run start | 1,226 | +87.6 | +106.7 | +8.5 | +98.2 | 0.70 | 18:00 (421), 17:00 (303), 5:00 (219), 19:00 (212), 6:00 (24) |
| Run end | 1,226 | -79.3 | -15.5 | +79.3 | -94.8 | 0.14 | 23:00 (391), 0:00 (234), 22:00 (149), 7:00 (148), 21:00 (139) |

Run starts by year (raw CN04 step, not net of the usual step): 2014 95 starts, BN139 +62.4, CN04 +74.7; 2015 106 starts, BN139 +50.2, CN04 +59.7; 2016 91 starts, BN139 +53.4, CN04 +21.4; 2017 126 starts, BN139 +57.0, CN04 +67.7; 2018 121 starts, BN139 +90.5, CN04 +96.1; 2019 178 starts, BN139 +91.8, CN04 +98.7; 2020 72 starts, BN139 +120.1, CN04 +181.7; 2021 152 starts, BN139 +99.0, CN04 +148.6; 2022 285 starts, BN139 +116.3, CN04 +147.7.
Hours are the files' time stamps.

## NB4 — search subsets, compute estimate and Chronos-Bolt timing (D40; NB4 grid not started)

**Search subsets** (`results/nb4_forecast/search_subsets.csv`; `forecast.search_subset`, ceil(0.3 n), NumPy seed 38;
universe: buildings with ≥ 1 positive valid raw reading in 2014–2016, aggregates of guide §8):

Since D44 the aggregates search on every aggregate series of the variable (the file is rewritten; the
struck numbers are D40's).

| Variable | Buildings: universe → subset | Aggregates: universe → subset |
|---|---|---|
| Electricity | 139 → 42 | 5 → ~~2~~ 5 (D44) |
| Cooling | 96 → 29 | 5 → ~~2~~ 5 (D44) |
| Heat | 63 → 19 | 2 → ~~1~~ 2 (D44) |
| PV | 46 → 14 | 1 → 1 (D44) |

Guide §8 lists 89–91 Cooling and 45 Heat buildings; the raw files have 96 and 63 with a positive reading in 2014–2016
(D40 open point 2).

**Compute estimate with the 30 % search subset** (`compute_estimate.json|csv`, `tools/nb4_compute_estimate.py`; this
machine, 8 threads; versions V0–V2, two horizons; series counts of guide §8; **projections**, linear in the stated
driver):

| Family | Basis | Development fold (h) | Test folds 2018–2022 (h) |
|---|---|---|---|
| LightGBM | NB4 smoke test: search 6,690 s and one refit 486 s for 139 series; 125 s per 2017 prediction; time ∝ training rows | 24.2 | 112.2 |
| Ridge | one fit 0.081 s on a random 26,280 × 300 design (not the real one) | 0.33 | 0.46 |
| MSTL + AutoETS, seasons (24, 168) only | one fit per series and issue time; mean 1.29 s | 24,154 (day-ahead alone 966) | 16,734 |
| MSTL + AutoETS, D38 grid | as above, mean 15.29 s | 286,201 (day-ahead alone 11,448) | 198,283 |
| N-HiTS, PatchTST | not timed (Colab GPU); per model and Tier A variable: 300 fits (dev), 300 (test) | — | — |
| Seasonal naive | no fitting | ≈ 0 | ≈ 0 |
| Chronos-Bolt base, 2,048 h context | see below | 255 | 1,277 |

LightGBM by variable (development fold, h): Electricity buildings 10.2, aggregates 0.40; Cooling buildings 6.4, aggregates 0.40; Heat buildings 3.2, aggregates 0.18; PV buildings 3.2, aggregates 0.15.

MSTL + AutoETS, fit + 24-step forecast on BN002 Electricity (V0) ending 2016-12-31 23:00 (s; damped not allowed /
allowed):

| Seasons | 4 weeks | 8 weeks | 13 weeks | 26 weeks | 52 weeks |
|---|---|---|---|---|---|
| [24, 168] | 0.23 / 0.26 | 0.49 / 0.55 | 0.83 / 0.83 | 1.57 / 1.60 | 3.23 / 3.31 |
| [24, 168, 8766] | 1.05 / 1.10 | 3.32 / 3.34 | 7.11 / 7.89 | 27.91 / 28.28 | 105.89 / 107.06 |

`forward()` on a new window took as long as a fit, and allowing a damped trend did not change the forecasts on this
series (AutoETS chose no trend).

On this evidence MSTL + AutoETS was dropped (D42); Ridge is the classical baseline.

**Chronos-Bolt timing check** (`chronos_timing_sample7*.json`, `tools/chronos_timing.py`; Tier A = Electricity and
Cooling, every building and aggregate; development fold; day-ahead issued 23:00; V0; CPU, 8 threads, batch 256;
7 issue days, 1,638 contexts; chronos-forecasting 1.5.3, transformers 4.49.0, torch 2.2.0):

| Model, context | ms per context | Day-ahead, one version (h) | h = 1, one version (h) | Both horizons, V0–V2 (h) | Sanity: E buildings E^meas MASE, median (daily naive) |
|---|---|---|---|---|---|
| chronos-bolt-base, 2,048 h | 143.5 | 3.41 | 81.7 | 255.4 | 0.578 (0.793) |
| chronos-bolt-base, 512 h | 28.4 | 0.67 | 16.2 | 50.6 | 0.568 (0.793) |
| chronos-bolt-small, 2,048 h | 30.0 | 0.71 | 17.1 | 53.3 | 0.589 (0.793) |

h = 1 needs one context per target hour (24 times the day-ahead contexts). The sanity MASE is on 7 days of January
2017 (137 buildings) and is not a result. Model download and load: 125 s (base).

## NB4 — series universe per fold and the E^del split (D43)

Source: `results/nb4_forecast/universe_counts.csv`, `guide_count_check.csv`, `edel_split_counts.csv`,
`universe_summary.json` (`tools/nb4_universe.py`). Universe = buildings with a positive valid raw reading in the
fold's training years. Present = at least one usable training target in the version (aggregates in V1 and V3: the D20
fold rule).

**Buildings** (universe; EX members in it; present in each of V0, V1, V2 and V3, which is the same number in every
version and fold). *Before D47; since D47 V1–V3 hold the EX members, see the D47 section below:*

| Fold (training years) | Electricity | Cooling | Heat | PV |
|---|---|---|---|---|
| dev (2014–2016) | 139; 0; 139 | 96; 11; 85 | 63; 19; 44 | 46; 0; 46 |
| 2018 (2014–2017) | 143; 0; 143 | 100; 11; 89 | 64; 20; 44 | 46; 0; 46 |
| 2019 (2014–2018) | 145; 0; 145 | 102; 11; 91 | 65; 20; 45 | 46; 0; 46 |
| 2020–2022 | 146; 0; 146 | 102; 11; 91 | 65; 20; 45 | 46; 0; 46 |

**Aggregates** (of the guide's list: Electricity and Cooling 5, Heat 2, PV 1), present in V0 / V1 / V2 / V3:

| Fold | Electricity | Cooling | Heat | PV |
|---|---|---|---|---|
| dev | 5 / 3 / 5 / 2 | 5 / 3 / 5 / 2 | 2 / 2 / 2 / 2 | 1 / 1 / 1 / 1 |
| 2018 | 5 / 4 / 5 / 3 | 5 / 4 / 5 / 3 | 2 / 2 / 2 / 2 | 1 / 1 / 1 / 1 |
| 2019–2020 | 5 / 3 / 5 / 3 | 5 / 4 / 5 / 3 | 2 / 2 / 2 / 2 | 1 / 1 / 1 / 1 |
| 2021 | 5 / 3 / 5 / 3 | 5 / 5 / 5 / 4 | 2 / 2 / 2 / 2 | 1 / 1 / 1 / 1 |
| 2022 | 5 / 3 / 5 / 3 | 5 / 5 / 5 / 4 | 2 / 2 / 2 / 2 | 1 / 1 / 1 / 0 |

**The guide's counts** (`guide_count_check.csv`, 2014–2022): buildings with a positive published value: Electricity 146,
Cooling 89 (91 with any value other than −1), Heat 45, PV 46. With a positive valid raw reading: 146, 102, 65, 46. EX
columns: 0, 11, 25, 0.

**E^del split per evaluation year** (cells; buildings):
- **E^del-col** (EX columns): Cooling 96,173–96,624 cells (11 buildings); Heat 218,576–219,598 (25). Electricity and
  PV: none.
  - Before D47, no version held an EX column: V0 has −1, and V1–V3 set code-4 cells to NaN. So no training version
    could forecast these series (D43 open point, resolved by D47; see the D47 section below).
- **E^del-cell** (code-4 cells in other columns), inside the fold's universe:
  - Electricity: 0 (2017), 4, 2, 5, 2, 16 (2018–2022).
  - Cooling: 0 (2017), 1,591, 1,652, 1,257, 511, 597.
  - Heat, PV: none.
  - The 1 Electricity and 7 Cooling code-4 cells of 2017 are in buildings with no positive reading in 2014–2016.

**Search subsets against the development-fold scope:** the fixed building subsets (D40 b) hold 1 Cooling and 4 Heat EX
buildings, which no version has. In the run, the effective subsets are Electricity 42, Cooling 28, Heat 15, PV 14.

## NB4 — N-HiTS and PatchTST timing check (D45; run 2026-12-07 on a Colab T4)

Source: `results/nb4_forecast/deep_timing/` — `run_<model>_<horizon>_<scope>.json`, `summary.json`, `timing_fits.csv`,
`projection.csv`, `projection.json` (`notebooks/NB4_deep_timing.ipynb` run by the author; `tools/nb4_deep_pull.py`:
bundle hash and GPU checked). Tesla T4; Python 3.13.16, torch 2.14.1+cu130, CUDA 13.0, neuralforecast 3.0.2,
pytorch-lightning 2.6.6, ray 2.45.0; windows built on demand (`deep._create_windows_lowmem`, same fits as the library's
code). The bundle holds 139 Electricity buildings in scope (search subset 42) and 35,064 hours (2014-01-01 00:00 to
2017-12-31 23:00); V0; seed 0; one configuration per model (`deep.TIMING_CONFIGS`); 1,000 steps, a validation check
every 100 steps on 2017, early stopping off. Finding F37.

| model | horizon | fit, 42 series (s) | fit, 139 (s) | predict, 42 (s) | predict, 139 (s) | a (s) | b (s/series) | 2017 E^meas MASE median, 139 (mean); budget-capped | best validation check |
|---|---|---|---|---|---|---|---|---|---|
| NHITS | h1 | 112.4 | 221.9 | 3.6 | 12.3 | 65.0 | 1.13 | 0.443 (0.467) | step 1000 of 1000 |
| NHITS | da | 60.7 | 85.8 | 0.3 | 0.9 | 49.8 | 0.26 | 0.780 (0.807) | step 1000 of 1000 |
| PatchTST | h1 | 332.5 | 743.2 | 17.3 | 57.2 | 154.7 | 4.23 | 0.401 (0.408) | step 1000 of 1000 |
| PatchTST | da | 142.5 | 160.5 | 0.8 | 2.4 | 134.7 | 0.19 | 0.673 (0.708) | step 700 of 1000 |

fit(n) = a + b·n from the two fits (a: training steps and fixed cost; b·n: the validation passes). The 8 fits and
predictions took 1,954.5 s in all. The validation loss was lowest at the last check (step 1,000) in 6 of the 8 runs
(all but PatchTST day-ahead on 139, best at 700, and PatchTST h = 1 on 42, best at 900). The MASE column is a sanity
check, not a result: seed 0, one configuration without a search, scored on 2017, the year the dev fold selects on. The
daily seasonal naive has median 0.946 on the same buildings and cells.

**Projection** (`projection.json`; NB4's deep-model grid on one T4 at this speed; Electricity and Cooling, buildings
and aggregates, V0–V2. Development fold: 20 search fits on the search subset and 5 refits on all series, each with a
2017 prediction. Test folds 2018–2022: 5 seeds, training cost a plus prediction, no validation):

| model | horizon | development fold (h) | test folds (h) |
|---|---|---|---|
| NHITS | h1 | 8.22 | 5.87 |
| NHITS | da | 4.77 | 4.19 |
| PatchTST | h1 | 23.63 | 15.06 |
| PatchTST | da | 11.70 | 11.32 |
| NHITS | both | 12.98 | 10.06 |
| PatchTST | both | 35.33 | 26.38 |
| all | | 48.32 | 36.44 |

By variable and level (development, test, h): Electricity buildings 16.52, 10.01; Electricity aggregates 8.99, 8.47;
Cooling buildings 13.81, 9.49; Cooling aggregates 8.99, 8.47. Per version about 16.1 (development) and 12.1 (test).
PatchTST is 72.8 % of the total. Assumptions (`projection.json`): fixed 1,000 steps; a linear fit through two points;
the test folds cost a per fit (no validation); aggregates and Cooling use the Electricity-building timing with their
own series counts; one configuration per model (other configurations of the search cost more or less).

**Re-projection under D49** (`projection_d49.csv`, `projection_d49.json`; `tools/nb4_deep_projection.py`): N-HiTS at
h = 1 and day-ahead, PatchTST day-ahead only; development fold: buildings 20 (or 10) search fits on the subset and 5
refits on all buildings, aggregates 5 refits with the building configuration (no search); test folds as above; 1,000
steps. GPU-hours on one T4:

| model | horizon | development, 20 configurations | development, 10 configurations | test folds |
|---|---|---|---|---|
| NHITS | h1 | 5.88 | 4.09 | 5.87 |
| NHITS | da | 3.07 | 2.08 | 4.19 |
| PatchTST | da | 7.18 | 4.81 | 11.32 |
| all | | 16.13 | 10.99 | 21.38 |

Total (development + test folds): **37.51** with 20 configurations, above the 35 GPU-hour limit of D49
item 4; **32.37** with 10. The development fold alone: search 10.28 and refits 5.84 (20
configurations). Test folds by level: buildings 10.97, aggregates 10.42 (with few series the per-fit cost a
dominates). Budget statistics of the 8 timing fits (`timing_budget.csv`, D49 item 3): the validation loss fell over
the last 100 steps in 7 of 8; the lowest loss was at step 1,000 in 6 of 8. Deep-model results are labelled
"budget-capped" (D49). Accepted by the author (D49 amended, 2026-12-08): 20 configurations for both deep models,
37.51 GPU-hours; the development-fold loop is prepared (D50).

**Development-fold loop (D50): complete** — 540 of 540 units, 15.82 GPU-hours on Colab T4s in 5 sessions (2026-12-08 to 2026-12-12); scores in "NB4 — deep models on the development fold" below.

N-HiTS scaler check (D45 a; `results/nb4_forecast/deep_timing/scaler_check.csv`, `tools/nb4_deep_scaler_check.py`;
CPU, separate environment): 6 buildings, V0, day-ahead, 30 steps, seed 0; 2017 E^meas MASE median over the 6:

| N-HiTS scaler | exogenous columns | MASE median |
|---|---|---|
| robust | yes | 10.252 |
| robust | no | 0.646 |
| standard | yes | 14.044 |
| identity | yes | 0.908 |

These are not results; they show that per-window scaling of the exogenous columns breaks N-HiTS here.

## D47 rebuild — V1–V3 keep the valid raw readings of code 4 cells

Source: `results/nb2_versions/code4_cells.csv`, `d47_version_change.csv`, `d47_fold_rule_change.csv`,
`d47_checks.json` (`tools/d47_compare.py`, against a copy of the pre-D47 version files); `results/nb4_forecast/`
`universe_counts.csv`, `edel_split_counts.csv`, `universe_summary.json` (`tools/nb4_universe.py`). NB2 re-run
2026-12-06: 91 of 91 checks true (20 new D47 checks), 72 unit tests pass, rebuild from the archive 102 of 102 arrays
identical.

**Unchanged (checks, `d47_checks.json`, all true):** V0, every flag array (m, Z, NI, M, Magg, EX; hourly G, B, C),
V2's `r5_outlier` and V3's S-H-ESD arrays (removals, rounding level, at cap) are byte-identical to the pre-D47 files.
Every changed V1 and V3 building cell is a code 4 cell.
- **NB3 is unaffected:** it read only the raw values, the flags and `r5_outlier` (`NB3_inputs_unchanged` = true).
- **F29 is unaffected:** `tools/mostly_zero_columns.py` reads only V3's S-H-ESD arrays (`F29_V3_inputs_unchanged`).
- **The NB4 smoke test (F33) is unaffected:** the only Electricity code 4 cell up to 2017 is BN142 (2017-12-18
  05:00), which is not among the smoke test's 139 buildings.
- The search subsets (`search_subsets.csv`) and the E^rep counts (`results/evaluation_sets/`) were re-run and did not
  change.

**Code 4 cells with a valid raw reading** (`code4_cells.csv`): Electricity 31 (none in EX columns); PV 0; Cooling
873,172 (867,539 in the 11 EX columns, 5,633 in other columns); Heat 1,971,691 (all in the 25 EX columns). None is Z
(Electricity, PV) and none is removed by R5. They keep their value in V1 and V2. In V3, S-H-ESD removes all 31
Electricity cells, 18,023 Cooling and 27,709 Heat cells (V3 keeps 0; 855,149; 1,943,982).

**Changed counts per version × variable** (building cells, 147 × 78,888 per variable; before → after;
`d47_version_change.csv`). Not installed and the truth cells M = 1 did not change; PV did not change in any version.

| Version | Electricity | Cooling | Heat |
|---|---|---|---|
| V1 present | 10,812,270 → 10,812,301 | 6,863,997 → 7,737,169 | 3,485,433 → 5,457,124 |
| V1 missing | 320,188 → 320,157 | 910,623 → 37,451 | 1,975,407 → 3,716 |
| V2 present | 11,096,845 → 11,096,876 | 6,863,997 → 7,737,169 | 3,485,428 → 5,457,119 |
| V2 missing | unchanged (34,495) | 905,785 → 34,666 | 1,975,200 → 3,412 |
| V2 filled by us (R6) | 1,118 → 1,087 | 4,838 → 2,785 | 212 → 309 |
| V3 present | unchanged (10,768,236) | 6,821,403 → 7,676,552 | 3,445,433 → 5,389,415 |
| V3 missing | unchanged (364,222) | 953,217 → 98,068 | 2,015,407 → 71,425 |
| Not installed (V1–V3) | 464,078 | 3,821,916 | 6,135,696 |

- V2: the 31 Electricity code 4 cells and 2,093 Cooling code 4 cells were R6 fills before D47 (short gaps); they now
  hold the raw reading. R6 now fills 40 Cooling and 97 Heat cells that are not code 4 (gaps next to a code 4
  reading); these are the only V2 cells that changed and are not code 4.
- Aggregate hours present (V1): Electricity 199,987 → 200,011 (+24); Cooling 323,800 → 334,153 (+10,353); Heat and PV
  unchanged. V3 Cooling: 290,099 → 295,433 (+5,334). V2 aggregate status did not change (its values did where a code
  4 reading replaced an R6 fill).

**D20 50 % fold rule** (`v1_aggregate_folds.csv`, `v3_aggregate_folds.csv`, `d47_fold_rule_change.csv`): two of 240
cells (variable × aggregate × fold × V1/V3) change, both to pass:
- V1, Cooling Total, test 2020: present share 46.84 % → 52.28 %.
- V3, Cooling CN03, test 2020: 49.63 % → 52.84 %.
- Other shares rise without crossing 50 %, e.g. V1 Cooling Total 39.82 → 43.25 % (2019), 52.18 → 58.54 % (2021);
  V1 Electricity Total by at most 0.02 points. The V1 table after D47 is in the NB2 part 2 section above.

**Universe per fold** (D43; buildings: universe; EX in it; present in V0; present in V1, V2 and V3; universe tool):

| Fold (training years) | Electricity | Cooling | Heat | PV |
|---|---|---|---|---|
| dev (2014–2016) | 139; 0; 139; 139 | 96; 11; 85; 96 | 63; 19; 44; 63 | 46; 0; 46; 46 |
| 2018 (2014–2017) | 143; 0; 143; 143 | 100; 11; 89; 100 | 64; 20; 44; 64 | 46; 0; 46; 46 |
| 2019 (2014–2018) | 145; 0; 145; 145 | 102; 11; 91; 102 | 65; 20; 45; 65 | 46; 0; 46; 46 |
| 2020–2022 | 146; 0; 146; 146 | 102; 11; 91; 102 | 65; 20; 45; 65 | 46; 0; 46; 46 |

- Checks (`universe_summary.json`): `ex_absent_from_V0`, `ex_in_universe_present_in_V1_V2_V3` and
  `universe_contains_present` are true.
- Aggregates present in V0 / V1 / V2 / V3: unchanged except Cooling test 2020, V1 4 → 5 (Total passes the fold rule).
- The V0–V1–V2 comparison scope is unchanged (the universe minus its EX members). The scope V1–V2 (E^del-col) has
  every universe building.

**E^del split per evaluation year** (`edel_split_counts.csv`; cells with a valid raw reading; "in universe" = buildings
of that fold's universe):

| Evaluation year | E^del-col Cooling (in universe) | E^del-col Heat (in universe) | E^del-cell Electricity (in universe) | E^del-cell Cooling (in universe) |
|---|---|---|---|---|
| 2017 (dev) | 96,360; 11 bld (96,360; 11) | 218,986; 25 bld (166,426; 19) | 1 (0) | 7 (0) |
| 2018 | 96,360; 11 (96,360; 11) | 218,975; 25 (175,175; 20) | 5 (4) | 1,591 (1,591) |
| 2019 | 96,360; 11 (96,360; 11) | 219,000; 25 (175,200; 20) | 2 (2) | 1,652 (1,652) |
| 2020 | 96,624; 11 (96,624; 11) | 219,598; 25 (175,678; 20) | 5 (5) | 1,257 (1,257) |
| 2021 | 96,173; 11 (96,173; 11) | 218,576; 25 (174,861; 20) | 2 (2) | 511 (511) |
| 2022 | 96,360; 11 (96,360; 11) | 218,997; 25 (175,197; 20) | 16 (16) | 597 (597) |

- Electricity and PV have no E^del-col; Heat and PV have no E^del-cell.
- **Zero readings (F35):** every Cooling E^del-col cell in the universe is 0 in every evaluation year (all 11
  columns read 0 all year). Heat E^del-col cells that are 0: 144,743 (2017), 153,702, 160,822, 167,562, 167,466,
  167,999 (2018–2022); columns that read 0 all year: 10, 10, 11, 12, 13, 13; the largest reading 1.87, 4.24, 3.02,
  1.06, 0.43, 0.87. No E^del-cell cell is 0 (`edel_split_counts.csv`, columns `*_zero`, `*_all_zero`,
  `del_col_max_in_universe`).
- EX columns with a value in the evaluation year: V0 0; V1, V2 and V3 all (Cooling 11, Heat 25). For V0 E^del-col is
  "no series, not forecastable": in 2017, 96,360 Cooling cells in 11 buildings and 166,426 Heat cells in 19 buildings
  of the development universe (`results/nb4_forecast/dev/coverage_E_del_col.csv` since D48, written by the report).

**Development-loop reruns (D47 g; `data/interim/nb4_dev/rerun_plan.csv`, dry run):** 32 of the 97 finished units
have a new input hash and are rerun: naive and Ridge for Electricity aggregates (V1, V2), Cooling buildings and
aggregates (V1, V2), Heat buildings (V1, V2). The other 65 (every V0 unit; Electricity buildings, whose development
inputs have no code 4 cell in a universe building; Heat aggregates; PV) are kept, with LightGBM Electricity buildings
h = 1 V0. Series per rerun unit: Cooling buildings 84 → 95, Heat buildings 44 → 63; aggregates unchanged (Electricity
V1 3, V2 5; Cooling V1 3, V2 5).

## D48 — zero-scale guard, E^del-col coverage and positive cells, EX-column years (counts; no score yet)

Source: `results/nb4_forecast/` `eval_scale_status.csv`, `universe_counts.csv` (`eval_scale_zero`,
`eval_scale_no_pairs`), `edel_split_counts.csv` (`del_col_cells_in_universe_positive`,
`del_col_buildings_in_universe_positive`), `ex_column_positive_years.csv`, `universe_summary.json`
(`tools/nb4_universe.py`, re-run 2026-12-06; checks true, including `del_col_zero_plus_positive_equals_cells` and
`ex_positive_hours_add_up`; `universe_series.csv.gz` unchanged, same MD5). Counts from training years (scales) and
raw readings (E^del-col); no model is fitted or scored on a test year.

**Series left out of MASE for a zero evaluation scale (D48 a):** Cooling BN055 and BN105 (buildings, not EX), in every
fold (dev, 2018–2022): every M = 1 pair in the training years is equal. No other series of any variable, level or
fold has a zero scale or lacks a pair; no EX column of any fold's universe has a zero scale (the 5 Heat EX columns
with no positive reading, BN107, BN108, BN111, BN112, BN113, are in no universe). BN055 Cooling is also left out of
the V1 and V2 development units, whose own-version training scale is 0 (`tools/nb4_dev_run.py`, `dropped`).

**E^del-col coverage and positive cells per evaluation year** (universe buildings; `edel_split_counts.csv`):

| Evaluation year | Cooling: buildings; cells; positive cells | Heat: buildings; cells; positive cells (buildings) |
|---|---|---|
| 2017 (dev) | 11; 96,360; 0 | 19; 166,426; 21,683 (9) |
| 2018 | 11; 96,360; 0 | 20; 175,175; 21,473 (10) |
| 2019 | 11; 96,360; 0 | 20; 175,200; 14,378 (9) |
| 2020 | 11; 96,624; 0 | 20; 175,678; 8,116 (8) |
| 2021 | 11; 96,173; 0 | 20; 174,861; 7,395 (7) |
| 2022 | 11; 96,360; 0 | 20; 175,197; 7,198 (7) |

- V0: "no series, not forecastable" for every row. V1–V3 hold every EX column of the universe (D47).
- E^del-col accuracy (secondary, D48 b) is scored on the positive cells only: Heat; Cooling reads "no positive cells".

**Positive raw readings of the EX columns** (`ex_column_positive_years.csv`; F35):
- Cooling (11): all in 2014–2016 (BN037, BN050, BN082, BN106: 2014–2015; BN107–BN109, BN111–BN113: 2014–2016;
  BN110: 2015, 21 hours). Largest readings: BN037 1,307.39; BN106 525.60; BN082 155.14; BN110 17.58; BN050 10.45;
  the others ≤ 0.62.
- Heat (25): 10 columns ending by 2016 (BN136 2014; BN037, BN050, BN055, BN082, BN087, BN105, BN106, BN110 2015;
  BN093 2016); 10 with positive readings in an evaluation year (BN072 to 2018, BN044 to 2020, BN120 to 2021; BN038,
  BN047, BN058, BN074, BN088, BN147 to 2022; BN133 2017–2022 only); 5 with none.
- Q75 of each EX column's valid raw readings over 2014–2022 is 0 (11 Cooling, 25 Heat; column `q75_valid_raw`).

**Report rows (D48 c, applied in `tools/nb4_dev_report.py`):** headline MASE, median over series, all cells (PV:
daytime nMAE, D35); secondary rows Heat and Cooling truth > 0 (E^all, E^meas, E^rep), PV MASE on all cells ("includes
night zeros"), E^del-col raw > 0 (V1, V2). A code
check of the report on the units finished so far passed its checks; its outputs were deleted, not committed, and no
score from it is cited.

## NB4 — development fold (selection year, not out-of-sample)

Source: `results/nb4_forecast/dev/` — `scores.csv`, `scores_seed.csv`, `per_series.csv.gz`, `selected.csv`,
`runtime.csv`, `runtime_outliers.csv`, `coverage_E_del_col.csv`, `series_left_out.csv`, `summary.json`, `tables.md`
(`tools/nb4_dev_report.py`, 2026-12-07, from the 144 unit files in `runs/`; checks all true; Ridge rows rerun with the D52 α grid and the report regenerated on 2026-12-12, see "Ridge α grid widened (D52)" below). Train 2014–2016, score
2017. **2017 is the year the configurations were selected on: these scores are not out-of-sample.** Cells: median over
series (series mean; leave-one-series-out range of the mean); LightGBM: mean over seeds 0–2. Scope V0V1V2: the series
present in every version, scored on the same cells (cell counts equal across versions in every headline row). MASE; PV
headline = daytime nMAE (D35). Finding F36. Full grid (aggregates, E^all for every model, secondary rows):
`tables.md`.

**Buildings, E^meas, headline:**

| variable | horizon | model | series | V0 | V1 | V2 |
|---|---|---|---|---|---|---|
| E | da | naive_daily | 139 | 0.946 (1.007; 0.996–1.012) | 0.952 (1.142; 1.007–1.148) | 0.946 (1.142; 1.008–1.149) |
| E | da | naive_weekly | 139 | 0.956 (1.023; 0.994–1.028) | 0.956 (1.094; 1.019–1.099) | 0.956 (1.100; 1.024–1.105) |
| E | da | ridge | 139 | 0.717 (0.766; 0.755–0.768) | 0.714 (0.882; 0.762–0.886) | 0.710 (0.880; 0.759–0.884) |
| E | da | lgbm | 139 | 0.587 (0.626; 0.614–0.629) | 0.585 (0.672; 0.623–0.675) | 0.588 (0.675; 0.626–0.678) |
| E | h1 | naive_daily | 139 | 0.946 (1.007; 0.996–1.012) | 0.952 (1.142; 1.007–1.148) | 0.946 (1.142; 1.008–1.149) |
| E | h1 | naive_weekly | 139 | 0.956 (1.023; 0.994–1.028) | 0.956 (1.094; 1.019–1.099) | 0.956 (1.100; 1.024–1.105) |
| E | h1 | ridge | 139 | 0.433 (0.472; 0.460–0.474) | 0.436 (0.553; 0.476–0.556) | 0.434 (0.548; 0.471–0.550) |
| E | h1 | lgbm | 139 | 0.391 (0.408; 0.400–0.410) | 0.387 (0.419; 0.403–0.421) | 0.391 (0.423; 0.407–0.425) |
| C | da | naive_daily | 83 | 0.659 (0.787; 0.770–0.795) | 0.659 (0.822; 0.802–0.831) | 0.659 (0.822; 0.802–0.831) |
| C | da | naive_weekly | 83 | 1.029 (1.020; 1.012–1.030) | 1.030 (1.051; 1.029–1.061) | 1.030 (1.051; 1.029–1.061) |
| C | da | ridge | 83 | 0.652 (0.686; 0.676–0.691) | 0.670 (0.772; 0.722–0.778) | 0.667 (0.773; 0.718–0.778) |
| C | da | lgbm | 83 | 0.493 (0.518; 0.509–0.523) | 0.498 (0.526; 0.514–0.531) | 0.499 (0.528; 0.514–0.534) |
| C | h1 | naive_daily | 83 | 0.659 (0.787; 0.770–0.795) | 0.659 (0.822; 0.802–0.831) | 0.659 (0.822; 0.802–0.831) |
| C | h1 | naive_weekly | 83 | 1.029 (1.020; 1.012–1.030) | 1.030 (1.051; 1.029–1.061) | 1.030 (1.051; 1.029–1.061) |
| C | h1 | ridge | 83 | 0.355 (0.406; 0.398–0.409) | 0.355 (0.436; 0.419–0.440) | 0.355 (0.436; 0.418–0.439) |
| C | h1 | lgbm | 83 | 0.279 (0.307; 0.303–0.311) | 0.286 (0.321; 0.308–0.325) | 0.285 (0.320; 0.308–0.324) |
| H | da | naive_daily | 44 | 0.604 (0.654; 0.623–0.670) | 0.654 (0.688; 0.658–0.704) | 0.654 (0.688; 0.658–0.704) |
| H | da | naive_weekly | 44 | 1.015 (1.068; 1.020–1.093) | 1.062 (1.121; 1.074–1.147) | 1.062 (1.121; 1.074–1.147) |
| H | da | ridge | 44 | 0.727 (0.866; 0.799–0.879) | 0.729 (1.033; 0.954–1.049) | 0.731 (1.029; 0.953–1.046) |
| H | da | lgbm | 44 | 0.514 (0.600; 0.573–0.614) | 0.544 (0.622; 0.596–0.636) | 0.544 (0.616; 0.589–0.630) |
| H | h1 | naive_daily | 44 | 0.604 (0.654; 0.623–0.670) | 0.654 (0.688; 0.658–0.704) | 0.654 (0.688; 0.658–0.704) |
| H | h1 | naive_weekly | 44 | 1.015 (1.068; 1.020–1.093) | 1.062 (1.121; 1.074–1.147) | 1.062 (1.121; 1.074–1.147) |
| H | h1 | ridge | 44 | 0.476 (0.531; 0.507–0.540) | 0.458 (0.622; 0.571–0.633) | 0.457 (0.622; 0.571–0.633) |
| H | h1 | lgbm | 44 | 0.343 (0.384; 0.359–0.393) | 0.356 (0.390; 0.365–0.399) | 0.360 (0.391; 0.366–0.400) |
| PV | da | naive_daily | 46 | 0.069 (0.070; 0.069–0.070) | 0.069 (0.100; 0.069–0.101) | 0.069 (0.098; 0.069–0.099) |
| PV | da | naive_weekly | 46 | 0.087 (0.090; 0.088–0.090) | 0.086 (0.131; 0.088–0.132) | 0.087 (0.128; 0.089–0.130) |
| PV | da | ridge | 46 | 0.070 (0.078; 0.073–0.078) | 0.070 (0.108; 0.075–0.109) | 0.070 (0.104; 0.077–0.105) |
| PV | da | lgbm | 46 | 0.053 (0.057; 0.055–0.057) | 0.053 (0.094; 0.055–0.095) | 0.053 (0.084; 0.055–0.085) |
| PV | h1 | naive_daily | 46 | 0.069 (0.070; 0.069–0.070) | 0.069 (0.100; 0.069–0.101) | 0.069 (0.098; 0.069–0.099) |
| PV | h1 | naive_weekly | 46 | 0.087 (0.090; 0.088–0.090) | 0.086 (0.131; 0.088–0.132) | 0.087 (0.128; 0.089–0.130) |
| PV | h1 | ridge | 46 | 0.045 (0.048; 0.047–0.048) | 0.045 (0.072; 0.046–0.073) | 0.045 (0.065; 0.046–0.065) |
| PV | h1 | lgbm | 46 | 0.033 (0.037; 0.035–0.037) | 0.034 (0.046; 0.035–0.046) | 0.033 (0.045; 0.035–0.045) |

**Buildings, E^all, headline, LightGBM:**

| variable | horizon | model | series | V0 | V1 | V2 |
|---|---|---|---|---|---|---|
| E | da | lgbm | 139 | 0.591 (0.632; 0.620–0.635) | 0.590 (0.809; 0.665–0.813) | 0.592 (0.779; 0.637–0.783) |
| E | h1 | lgbm | 139 | 0.393 (0.412; 0.404–0.414) | 0.394 (0.619; 0.430–0.622) | 0.394 (0.607; 0.417–0.611) |
| C | da | lgbm | 83 | 0.495 (0.536; 0.527–0.541) | 0.499 (0.608; 0.554–0.615) | 0.500 (0.611; 0.557–0.618) |
| C | h1 | lgbm | 83 | 0.283 (0.323; 0.315–0.326) | 0.289 (0.414; 0.357–0.419) | 0.289 (0.413; 0.356–0.418) |
| H | da | lgbm | 44 | 0.563 (0.614; 0.587–0.629) | 0.573 (0.678; 0.653–0.693) | 0.564 (0.670; 0.644–0.685) |
| H | h1 | lgbm | 44 | 0.367 (0.397; 0.371–0.406) | 0.382 (0.471; 0.446–0.482) | 0.381 (0.472; 0.447–0.482) |
| PV | da | lgbm | 46 | 0.054 (0.056; 0.055–0.057) | 0.054 (0.154; 0.057–0.157) | 0.054 (0.126; 0.056–0.128) |
| PV | h1 | lgbm | 46 | 0.034 (0.036; 0.035–0.036) | 0.034 (0.119; 0.036–0.121) | 0.033 (0.109; 0.035–0.110) |

**Buildings, E^rep (truth = the raw readings HEEW replaced), headline, daily seasonal naive and LightGBM:**

| variable | horizon | model | series | V0 | V1 | V2 |
|---|---|---|---|---|---|---|
| E | da | naive_daily | 7 | 22.480 (76.847; 23.203–88.027) | 19.555 (59.060; 17.607–68.707) | 19.555 (59.062; 17.609–68.707) |
| E | da | lgbm | 7 | 22.086 (73.302; 19.008–83.978) | 13.533 (42.998; 12.686–49.885) | 13.705 (43.640; 12.969–50.636) |
| E | h1 | naive_daily | 7 | 22.480 (76.847; 23.203–88.027) | 19.555 (59.060; 17.607–68.707) | 19.555 (59.062; 17.609–68.707) |
| E | h1 | lgbm | 7 | 20.334 (71.146; 16.532–81.759) | 7.575 (22.540; 8.584–26.148) | 7.742 (22.894; 8.738–26.553) |
| C | da | naive_daily | 11 | 18.363 (25.801; 22.764–27.311) | 12.234 (18.884; 15.133–20.464) | 12.234 (18.884; 15.133–20.464) |
| C | da | lgbm | 11 | 18.216 (24.206; 20.611–26.183) | 12.379 (18.635; 14.548–20.207) | 12.478 (18.620; 14.529–20.189) |
| C | h1 | naive_daily | 11 | 18.363 (25.801; 22.764–27.311) | 12.234 (18.884; 15.133–20.464) | 12.234 (18.884; 15.133–20.464) |
| C | h1 | lgbm | 11 | 18.271 (23.737; 20.310–25.814) | 11.184 (15.928; 12.194–17.405) | 10.888 (15.808; 12.099–17.276) |
| H | da | naive_daily | 13 | 18.143 (41.536; 21.017–44.739) | 11.087 (36.131; 15.344–38.909) | 11.087 (36.131; 15.344–38.909) |
| H | da | lgbm | 13 | 18.413 (41.883; 21.635–45.043) | 12.069 (36.575; 16.068–39.330) | 11.997 (36.704; 16.205–39.474) |
| H | h1 | naive_daily | 13 | 18.143 (41.536; 21.017–44.739) | 11.087 (36.131; 15.344–38.909) | 11.087 (36.131; 15.344–38.909) |
| H | h1 | lgbm | 13 | 17.562 (41.915; 21.309–45.161) | 6.409 (30.989; 12.996–33.424) | 6.418 (31.157; 13.094–33.607) |
| PV | da | naive_daily | 3 | 0.294 (2.337; 0.204–3.449) | 0.087 (0.672; 0.075–0.977) | 0.087 (0.687; 0.075–0.998) |
| PV | da | lgbm | 3 | 0.225 (2.332; 0.185–3.425) | 0.124 (0.601; 0.087–0.877) | 0.131 (0.716; 0.090–1.050) |
| PV | h1 | naive_daily | 3 | 0.294 (2.337; 0.204–3.449) | 0.087 (0.672; 0.075–0.977) | 0.087 (0.687; 0.075–0.998) |
| PV | h1 | lgbm | 3 | 0.234 (2.330; 0.173–3.438) | 0.039 (0.424; 0.038–0.617) | 0.038 (0.442; 0.036–0.646) |

**E^del-col (D48).** Coverage first: V0 has no series ("no series, not forecastable") for Cooling's 11 EX buildings
(96,360 cells, all raw 0) and Heat's 19 (166,426 cells, 21,683 with raw > 0 in 9 buildings); Electricity and PV have
no E^del-col cell. Accuracy second, cells with raw > 0, V1- and V2-trained models; Cooling: "no positive cells". Heat:

| variable | horizon | model | series | V0 | V1 | V2 |
|---|---|---|---|---|---|---|
| H | da | naive_daily | 9 | – | 1.713 (6.347; 2.011–7.077) | 1.713 (6.347; 2.011–7.077) |
| H | da | naive_weekly | 9 | – | 2.808 (8.548; 2.769–9.543) | 2.808 (8.548; 2.769–9.543) |
| H | da | ridge | 9 | – | 2.057 (6.121; 2.426–6.792) | 2.052 (6.119; 2.428–6.791) |
| H | da | lgbm | 9 | – | 1.930 (7.371; 2.113–8.224) | 1.929 (7.375; 2.126–8.233) |
| H | h1 | naive_daily | 9 | – | 1.713 (6.347; 2.011–7.077) | 1.713 (6.347; 2.011–7.077) |
| H | h1 | naive_weekly | 9 | – | 2.808 (8.548; 2.769–9.543) | 2.808 (8.548; 2.769–9.543) |
| H | h1 | ridge | 9 | – | 1.369 (4.260; 1.718–4.729) | 1.387 (4.263; 1.719–4.733) |
| H | h1 | lgbm | 9 | – | 0.922 (5.998; 1.457–6.695) | 0.917 (6.059; 1.463–6.763) |

BN088's MASE is 24.6–54.8 across models, horizons and versions; it sets the means.

**E^del-cell:** no cell in the 2017 universe (`edel_split_counts.csv`).

**Series left out (D48):** Cooling BN055 and BN105 (zero evaluation scale), in every unit; BN055 is also left out of
the V1 and V2 Cooling units (zero own-version training scale).

**Selections:** same configuration in V0, V1, V2: LightGBM 7 of 16 groups, Ridge 6 of 16. Ridge at a grid edge (D52 grid): 8 of
48 units, all at α = 1e-5 (D38 grid: 20 of 48, 11 at α = 1,000, 9 at α = 0.001). LightGBM refits at the 3,000-round cap: 46 of 144. Per unit:
`selected.csv`, `tables.md`.

**Runtime per family (wall time, local CPU, 8 threads):**

| family | units | recorded (h) | without the flagged excess (h) |
|---|---|---|---|
| seasonal naive | 48 | 0.003 | 0.003 |
| Ridge | 48 | 1.14 | 1.14 |
| LightGBM | 48 | 20.54 | 14.58 |

Ridge: the D52 rerun (2026-12-12), which shared the CPU with the D51 fold run and saves every fitted model; the D38-grid run took 0.61 h. The flagged excess is one LightGBM configuration (Cooling buildings, day-ahead, V2, configuration 5: 21,504 s against
27.9 s in V0 and V1), whose wall time spans a 5.1 h Windows standby.

## NB4 — deep models on the development fold (budget-capped; selection year, not out-of-sample)

Source: `results/nb4_forecast/dev/` (`tools/nb4_dev_report.py`, 2026-12-12) — `scores.csv` (column `budget_capped`),
`scores_seed.csv`, `per_series.csv.gz`, `selected.csv`, `lowest_median.csv`, `deep_budget.csv`, `summary.json`,
`tables.md`; the 540 Colab units in `results/nb4_forecast/dev_deep/units/` (D49, D50). Report checks all true, among
them `deep_series_equal_cpu_units` and `deep_cells_equal_lgbm` (the deep rows are scored on the same series and cells
as LightGBM's) and `no_test_year_used`. The CPU rows of every report file are unchanged by the join (compared with
the previous version). **Budget-capped:** every fit ran 1,000 steps and predicts with the weights of its best
validation check (D49 item 3, D50). N-HiTS (h = 1, day-ahead) and PatchTST (day-ahead), Electricity and Cooling only;
seeds 0–4 (cells: median over series, series mean, leave-one-series-out range of the mean, each averaged over the 5
seeds); the aggregates reuse the building configuration (D49 item 2). Same sets, scopes and rows as the section above
(D48). LightGBM rows repeated from it for reference. Finding F38.

**Buildings, E^meas, headline:**

| variable | horizon | model | series | V0 | V1 | V2 |
|---|---|---|---|---|---|---|
| E | da | lgbm | 139 | 0.587 (0.626; 0.614–0.629) | 0.585 (0.672; 0.623–0.675) | 0.588 (0.675; 0.626–0.678) |
| E | da | nhits (budget-capped) | 139 | 0.693 (0.722; 0.712–0.725) | 0.702 (0.819; 0.736–0.823) | 0.698 (0.818; 0.731–0.822) |
| E | da | patchtst (budget-capped) | 139 | 0.673 (0.705; 0.695–0.708) | 0.671 (0.833; 0.699–0.837) | 0.672 (0.839; 0.702–0.844) |
| E | h1 | lgbm | 139 | 0.391 (0.408; 0.400–0.410) | 0.387 (0.419; 0.403–0.421) | 0.391 (0.423; 0.407–0.425) |
| E | h1 | nhits (budget-capped) | 139 | 0.402 (0.414; 0.406–0.417) | 0.400 (0.446; 0.410–0.448) | 0.400 (0.447; 0.411–0.450) |
| C | da | lgbm | 83 | 0.493 (0.518; 0.509–0.523) | 0.498 (0.526; 0.514–0.531) | 0.499 (0.528; 0.514–0.534) |
| C | da | nhits (budget-capped) | 83 | 0.544 (0.579; 0.569–0.585) | 0.572 (0.619; 0.600–0.625) | 0.569 (0.622; 0.602–0.628) |
| C | da | patchtst (budget-capped) | 83 | 0.586 (0.614; 0.604–0.620) | 0.577 (0.635; 0.617–0.642) | 0.581 (0.639; 0.621–0.646) |
| C | h1 | lgbm | 83 | 0.279 (0.307; 0.303–0.311) | 0.286 (0.321; 0.308–0.325) | 0.285 (0.320; 0.308–0.324) |
| C | h1 | nhits (budget-capped) | 83 | 0.277 (0.305; 0.300–0.308) | 0.281 (0.319; 0.309–0.322) | 0.283 (0.321; 0.311–0.324) |

**Buildings, E^all, headline:**

| variable | horizon | model | series | V0 | V1 | V2 |
|---|---|---|---|---|---|---|
| E | da | lgbm | 139 | 0.591 (0.632; 0.620–0.635) | 0.590 (0.809; 0.665–0.813) | 0.592 (0.779; 0.637–0.783) |
| E | da | nhits (budget-capped) | 139 | 0.693 (0.725; 0.715–0.728) | 0.705 (0.880; 0.752–0.885) | 0.699 (0.871; 0.737–0.876) |
| E | da | patchtst (budget-capped) | 139 | 0.674 (0.708; 0.698–0.711) | 0.677 (0.932; 0.717–0.937) | 0.675 (0.925; 0.709–0.930) |
| E | h1 | lgbm | 139 | 0.393 (0.412; 0.404–0.414) | 0.394 (0.619; 0.430–0.622) | 0.394 (0.607; 0.417–0.611) |
| E | h1 | nhits (budget-capped) | 139 | 0.403 (0.418; 0.410–0.421) | 0.404 (0.632; 0.433–0.636) | 0.402 (0.621; 0.421–0.625) |
| C | da | lgbm | 83 | 0.495 (0.536; 0.527–0.541) | 0.499 (0.608; 0.554–0.615) | 0.500 (0.611; 0.557–0.618) |
| C | da | nhits (budget-capped) | 83 | 0.546 (0.596; 0.583–0.602) | 0.579 (0.713; 0.657–0.721) | 0.576 (0.715; 0.659–0.723) |
| C | da | patchtst (budget-capped) | 83 | 0.588 (0.630; 0.619–0.636) | 0.587 (0.728; 0.673–0.736) | 0.591 (0.733; 0.677–0.740) |
| C | h1 | lgbm | 83 | 0.283 (0.323; 0.315–0.326) | 0.289 (0.414; 0.357–0.419) | 0.289 (0.413; 0.356–0.418) |
| C | h1 | nhits (budget-capped) | 83 | 0.281 (0.320; 0.312–0.324) | 0.287 (0.435; 0.377–0.440) | 0.289 (0.436; 0.378–0.441) |

**Aggregates, scope V0V2 (5 series), E^meas, headline** (V0V1V2 and E^all: `tables.md`):

| variable | horizon | model | series | V0 | V2 |
|---|---|---|---|---|---|
| E | da | ridge | 5 | 0.608 (0.572; 0.541–0.609) | 0.588 (0.569; 0.537–0.603) |
| E | da | lgbm | 5 | 0.625 (0.606; 0.547–0.655) | 0.636 (0.612; 0.551–0.662) |
| E | da | nhits (budget-capped) | 5 | 0.758 (0.674; 0.635–0.726) | 0.718 (0.658; 0.617–0.706) |
| E | da | patchtst (budget-capped) | 5 | 0.668 (0.628; 0.600–0.662) | 0.626 (0.613; 0.587–0.644) |
| E | h1 | ridge | 5 | 0.386 (0.339; 0.314–0.365) | 0.379 (0.334; 0.309–0.361) |
| E | h1 | lgbm | 5 | 0.388 (0.351; 0.314–0.383) | 0.387 (0.350; 0.316–0.381) |
| E | h1 | nhits (budget-capped) | 5 | 0.321 (0.308; 0.285–0.330) | 0.309 (0.302; 0.278–0.323) |
| C | da | ridge | 5 | 0.567 (0.525; 0.469–0.571) | 0.624 (0.682; 0.523–0.764) |
| C | da | lgbm | 5 | 0.509 (0.600; 0.427–0.671) | 0.514 (0.578; 0.417–0.650) |
| C | da | nhits (budget-capped) | 5 | 0.610 (0.578; 0.494–0.632) | 0.598 (0.581; 0.496–0.637) |
| C | da | patchtst (budget-capped) | 5 | 0.574 (0.563; 0.509–0.599) | 0.583 (0.564; 0.514–0.602) |
| C | h1 | ridge | 5 | 0.288 (0.266; 0.224–0.296) | 0.287 (0.290; 0.253–0.326) |
| C | h1 | lgbm | 5 | 0.269 (0.308; 0.216–0.348) | 0.269 (0.324; 0.214–0.369) |
| C | h1 | nhits (budget-capped) | 5 | 0.252 (0.243; 0.203–0.269) | 0.262 (0.256; 0.211–0.285) |

**Buildings, E^rep, headline** (few series):

| variable | horizon | model | series | V0 | V1 | V2 |
|---|---|---|---|---|---|---|
| E | da | naive_daily | 7 | 22.480 (76.847; 23.203–88.027) | 19.555 (59.060; 17.607–68.707) | 19.555 (59.062; 17.609–68.707) |
| E | da | lgbm | 7 | 22.086 (73.302; 19.008–83.978) | 13.533 (42.998; 12.686–49.885) | 13.705 (43.640; 12.969–50.636) |
| E | da | nhits (budget-capped) | 7 | 20.767 (72.850; 18.560–82.974) | 14.752 (55.669; 14.347–64.396) | 12.629 (54.471; 13.339–62.991) |
| E | da | patchtst (budget-capped) | 7 | 21.696 (73.099; 18.784–83.656) | 12.369 (45.311; 13.051–52.418) | 12.718 (45.913; 13.293–53.164) |
| E | h1 | naive_daily | 7 | 22.480 (76.847; 23.203–88.027) | 19.555 (59.060; 17.607–68.707) | 19.555 (59.062; 17.609–68.707) |
| E | h1 | lgbm | 7 | 20.334 (71.146; 16.532–81.759) | 7.575 (22.540; 8.584–26.148) | 7.742 (22.894; 8.738–26.553) |
| E | h1 | nhits (budget-capped) | 7 | 20.452 (70.488; 15.749–80.803) | 7.380 (24.293; 7.581–28.164) | 6.783 (23.787; 7.125–27.574) |
| C | da | naive_daily | 11 | 18.363 (25.801; 22.764–27.311) | 12.234 (18.884; 15.133–20.464) | 12.234 (18.884; 15.133–20.464) |
| C | da | lgbm | 11 | 18.216 (24.206; 20.611–26.183) | 12.379 (18.635; 14.548–20.207) | 12.478 (18.620; 14.529–20.189) |
| C | da | nhits (budget-capped) | 11 | 17.806 (23.606; 20.247–25.664) | 11.843 (16.916; 12.690–18.354) | 12.112 (16.909; 12.756–18.358) |
| C | da | patchtst (budget-capped) | 11 | 18.309 (23.917; 20.596–25.751) | 10.868 (16.627; 12.645–17.954) | 10.814 (16.532; 12.636–17.854) |
| C | h1 | naive_daily | 11 | 18.363 (25.801; 22.764–27.311) | 12.234 (18.884; 15.133–20.464) | 12.234 (18.884; 15.133–20.464) |
| C | h1 | lgbm | 11 | 18.271 (23.737; 20.310–25.814) | 11.184 (15.928; 12.194–17.405) | 10.888 (15.808; 12.099–17.276) |
| C | h1 | nhits (budget-capped) | 11 | 18.209 (23.633; 20.265–25.731) | 5.561 (11.717; 8.804–12.803) | 5.402 (11.760; 8.845–12.852) |

**Lowest median per headline row** (`lowest_median.csv`; all models scored in the row; Heat and PV rows have no deep
model):

| level | scope | set | rows | lowest median: rows per model | rows with a deep model | rows where a deep model is lowest |
|---|---|---|---|---|---|---|
| aggregate | V0V1V2 | E_all | 24 | lgbm 14; nhits (budget-capped) 5; ridge 4; patchtst (budget-capped) 1 | 12 | 6 |
| aggregate | V0V1V2 | E_meas | 24 | lgbm 16; nhits (budget-capped) 4; ridge 3; patchtst (budget-capped) 1 | 12 | 5 |
| aggregate | V0V1V2 | E_rep | 24 | lgbm 12; nhits (budget-capped) 7; ridge 3; naive_daily 2 | 12 | 7 |
| aggregate | V0V2 | E_all | 16 | lgbm 10; nhits (budget-capped) 4; ridge 2 | 8 | 4 |
| aggregate | V0V2 | E_meas | 16 | lgbm 10; nhits (budget-capped) 4; ridge 2 | 8 | 4 |
| aggregate | V0V2 | E_rep | 16 | lgbm 9; nhits (budget-capped) 4; naive_daily 2; ridge 1 | 8 | 4 |
| building | V0V1V2 | E_all | 24 | lgbm 21; nhits (budget-capped) 3 | 12 | 3 |
| building | V0V1V2 | E_meas | 24 | lgbm 21; nhits (budget-capped) 3 | 12 | 3 |
| building | V0V1V2 | E_rep | 24 | ridge 9; nhits (budget-capped) 5; naive_weekly 4; lgbm 4; naive_daily 2 | 12 | 5 |

Building rows of E^meas and E^all where a deep model is lowest: N-HiTS in Cooling h = 1, all 3 versions, both sets
(margins to LightGBM 0.0003–0.0047; the s.d. of the median over seeds is 0.0008–0.0041 for both models in these rows).

**Step budget and GPU time** (`deep_budget.csv`; improving = validation-loss slope over the last 100 steps < 0; best at
the last check = the step-1,000 weights were restored):

| family | horizon | part | fits | improving at the last check | best at the last check | GPU h |
|---|---|---|---|---|---|---|
| nhits | da | aggregate_refit | 30 | 10 | 0 | 0.15 |
| nhits | da | refit | 30 | 24 | 24 | 1.05 |
| nhits | da | search | 120 | 99 | 92 | 2.69 |
| nhits | h1 | aggregate_refit | 30 | 23 | 20 | 0.19 |
| nhits | h1 | refit | 30 | 23 | 22 | 2.46 |
| nhits | h1 | search | 120 | 98 | 96 | 4.27 |
| patchtst | da | aggregate_refit | 30 | 12 | 3 | 1.06 |
| patchtst | da | refit | 30 | 19 | 14 | 1.25 |
| patchtst | da | search | 120 | 66 | 38 | 2.72 |

All deep fits: 374 of 540 still improving at the last check (N-HiTS 277 of 360, PatchTST 97 of 180); 309 of 540
best at step 1,000 (N-HiTS 254, PatchTST 55). GPU time 15.82 h (N-HiTS 10.80, PatchTST 5.03), all on a Tesla T4; the
D49 projection for the development fold was 16.13 h.

**Selections** (`selected.csv`): N-HiTS picked the same configuration in V0, V1 and V2 in 2 of 4 groups (Cooling
day-ahead: 9; Electricity h = 1: 16); PatchTST picked configuration 0 (the timing check's configuration) in all 6
groups, 0.0111–0.0355 below the second-best search score.

**Sessions** (by the units' finish times, UTC): 5 sessions on Colab T4s — 2026-12-08 07:41–10:35 (126 units, 2.92 GPU-h),
2026-12-10 07:57–10:48 (103, 2.88), 2026-12-10 20:28 – 12-11 00:20 (103, 3.90), 2026-12-11 06:42–08:19 (48, 1.58),
2026-12-11 21:51 – 12-12 02:27 (160, 4.55). Sessions 1–2 on the free tier (each ended by Colab's GPU usage limit);
the author then moved to Colab Pro for the rest. Software: Python 3.13.16 (126 units) and 3.13.18 (414 units);
otherwise identical (torch 2.14.1+cu130, neuralforecast 3.0.2, Lightning 2.6.6, numpy 2.4.6, pandas 2.2.3).

## NB4 — development fold: Ridge α grid widened (D52) and "lowest" or "tied" (D54)

Source: `results/nb4_forecast/dev/` regenerated on 2026-12-12 (`tools/nb4_dev_report.py`; `selected.csv`, `scores.csv`,
`lowest_median.csv`, `lowest_test.csv`, `summary.json`), Ridge unit files `runs/ridge_*.json` (D52 rerun, 48 units,
4,115 s). Development fold, 2017 = selection year. Finding F39.

**Refactor check:** the report's scoring moved to `src/nb4_scoring.py`; on the same inputs the pre-refactor code and the
new code give identical `scores_seed`, `scores`, `per_series`, `lowest_median`, `selected`, `series_left_out`,
`coverage_E_del_col` and `deep_budget` (exact frame equality); `summary.json` differs only by the new D54 key.

**Ridge grid (D52, `np.logspace(-5, 5, 20)`):**
- At a grid edge: 8 of 48 units (D38 grid: 20 of 48). All 8 at the lower edge α = 1e-5, all h = 1: Cooling aggregates
  V0 and V2, Heat aggregates V0 and V1, PV aggregates V0 and V2, PV buildings V0 and V1. In each, the search score at
  α = 1e-5 and at the next value (3.36e-5) differ by less than 5e-9 (relative): the score is flat there (the penalty
  no longer acts), so a still smaller α would not change the selection score.
- The 11 units at α = 1,000 before now select 784.8 (8 units) or 29,763.5 (3), inside the grid; of the 9 at α = 0.001,
  8 select 1e-5 and 1 selects 1.13e-4.
- The selected α changed in 39 of 48 units (corrected 2026-12-12 from "44": in 5 units, all α ≈ 6.158, the old and new
  grids contain the same value, 10^(15/19), and the two floats differ only in the 15th significant digit). New/old ratio
  0.01 (α = 0.001 → 1e-5) to 29.8 (1,000 → 29,763.5); |change| > 0.01 in 30 units (the other 9 changes are α = 0.001 →
  1e-5 or 1.13e-4, h = 1). Own-target MASE on all series (the selection uses the search subset): new ≤ old in 29 of 48,
  at most 12.1 % lower.
- Ridge headline medians (all levels, scopes and sets): 156 of 256 rows changed (101 lower, 55 higher), at most 13.2 %
  (relative). Building E^meas medians changed by at most 0.008 (tables above updated). The model with the lowest median
  is unchanged in all 192 headline rows (`lowest_median.csv` against the D38-grid version).
- Ridge headline medians changed by more than 0.01 (absolute) in 22 of the 192 scored rows (a row per scope), at most
  0.086 (Heat aggregates day-ahead V1, E^all, 0.701 → 0.615): 17 aggregate rows (Heat day-ahead 15, all three sets;
  Electricity h = 1 V1 E^rep; Cooling day-ahead V1 E^rep) and 5 building E^rep rows (Electricity day-ahead V1 and V2,
  Cooling day-ahead V1 and V2, Heat day-ahead V0; medians 10–17, relative change ≤ 0.6 %). Building E^meas and E^all:
  at most 0.0075 (from `scores.csv` against the version before commit 8beb412).

**"Lowest" or "tied" (D54), headline rows (192):**

| level | set | lowest | tied | not tested |
|---|---|---|---|---|
| building | E^meas | 21 | 3 | 0 |
| building | E^all | 21 | 3 | 0 |
| building | E^rep | 0 | 18 | 6 |
| aggregate | E^meas, E^all, E^rep | 0 | 0 | 120 |

- Every "lowest" row is LightGBM (42 rows: Electricity, Heat, PV both horizons, Cooling day-ahead; buildings, E^meas and
  E^all).
- Cooling h = 1 buildings, N-HiTS (lowest median) against LightGBM, 83 series: tied in all 3 versions and both sets;
  median paired difference −0.0021 to +0.0022; Holm-adjusted p 0.431–0.917 (raw p 0.144–0.917).
- E^rep buildings: 7 (Electricity), 11 (Cooling) and 13 (Heat) series: tied in all 18 tested rows (lowest Holm-adjusted p
  0.145, Heat h = 1 V0, Ridge against LightGBM); PV (3 series): not tested.
- Aggregates (≤ 5 series): not tested (ranking only).
- Families (fold × level × scope × set × subset × metric): 18 tested rows in each building MASE family (E^meas, E^all,
  E^rep), 6 in each building PV nMAE family (E^meas, E^all).

## NB4 — version effect = training + input effect, development fold (D53, D56; selection year)

Source: `results/nb4_forecast/version_effect/dev/` (`tools/nb4_version_effect.py`, rerun 2026-12-12 with D56;
`decomposition.csv`, `scores.csv`, `reproduction.csv`, `naive_fallback.csv`, `checks.json`). Label: **selection year**
(2017 selected the configurations). Medians over series, scope V0V1V2, headline rows (MASE; PV daytime nMAE). For V1
(and V2) against V0: total = S(V1, V1) − S(V0, V0) = training + input, with the headline (symmetric, D56) training
½[S(V1, V0) − S(V0, V0)] + ½[S(V1, V1) − S(V0, V1)] and input ½[S(V0, V1) − S(V0, V0)] + ½[S(V1, V1) − S(V1, V0)];
one-order versions: training with V0 inputs / with V1 (V2) inputs, input on the V0 / V1 (V2) model; interaction =
total − training with V0 inputs − input on the V0 model (F40). Finding F40.

**Checks:** S(A, A) from the swap code equals the saved prediction in 180 of 180 units × seeds (naives, Ridge, LightGBM
Heat and PV aggregates); training + input − total: at most 1.4e-17 in absolute value (312 rows). LightGBM: 12 of 16
units pending (development-fold boosters from the D51 run). Deep models: test folds only (D56).

**Seasonal naives:** the training effect measured with V0 inputs is exactly 0 in all 192 rows (V0 inputs never need the
fallback mean). Measured with V1 inputs it is non-zero in 18 rows, all V1 aggregate rows (gaps in the V1 aggregate
inputs make the naive use its training version's fallback mean): at most 0.016, so the headline (symmetric) training
effect is at most 0.008 there. In every building row and every V2 row the training effect is exactly 0 and the
version effect is the input effect. Buildings, Electricity, Cooling, Heat:

| set | daily: total = input | weekly: total = input |
|---|---|---|
| E^meas | 0.0000 to +0.0506 | 0.0000 to +0.0468 |
| E^all | 0.0000 to +0.0469 | 0.0000 to +0.1035 |
| E^rep | −7.06 to −2.93 | −10.34 to −5.29 |

**Ridge, buildings, Electricity, Cooling, Heat (ranges over variables × horizons × V1, V2):**

| set | total | training (headline) | input (headline) | training, V0 inputs | training, V1/V2 inputs | input, V0 model | input, V1/V2 model | interaction |
|---|---|---|---|---|---|---|---|---|
| E^meas | −0.0193 to +0.0177 | −0.0182 to +0.0167 | −0.0011 to +0.0044 | −0.0182 to +0.0156 | −0.0181 to +0.0177 | −0.0014 to +0.0034 | −0.0011 to +0.0053 | 0.0000 to +0.0021 |
| E^all | −0.0082 to +0.0185 | −0.0144 to +0.0170 | 0.0000 to +0.0285 | −0.0184 to +0.0156 | −0.0104 to +0.0184 | 0.0000 to +0.0245 | 0.0000 to +0.0325 | 0.0000 to +0.0080 |
| E^rep | −11.27 to −6.63 | −2.23 to −0.20 | −9.97 to −5.41 | −3.04 to −0.36 | −4.02 to −0.01 | −9.05 to −4.55 | −10.88 to −4.84 | −3.60 to +2.69 |

- E^rep (7, 11 and 13 series): the headline input effect is 78–97 % of the total in every row, the headline training
  effect 3–22 %. Largest training effects: Electricity h = 1 (−2.23 of −11.06 for V1; with V0 inputs −0.44, with V1
  inputs −4.02) and Cooling day-ahead (−1.70 of −7.88; −3.04 and −0.35). The two orders differ most where the
  interaction is large (Electricity h = 1 −3.60, Cooling day-ahead +2.69).
- E^meas and E^all: all parts within ±0.03. Cooling day-ahead's +0.015 to +0.019 total is training (+0.015 to +0.017);
  Heat h = 1 E^all: training −0.013 to −0.014, input +0.028 to +0.029.
- PV (daytime nMAE): |effects| ≤ 0.0011 on E^meas and E^all (one-order, F40); E^rep (3 series): h = 1 total −0.189 and
  −0.191, input −0.180 and −0.181 (headline); day-ahead total −0.028 and −0.029, training −0.015, input −0.013 and
  −0.014 (headline).
- Per model × variable × horizon × set: `decomposition.csv`.

## NB4 — D58 compute cut: test folds A and B, projections (before any test score)

Sources: `results/nb4_forecast/universe_counts.csv` (folds A, B; `tools/nb4_universe.py`, 2026-12-12),
`results/nb4_forecast/deep_timing/projection_d49.json` (plans d58, d58_nhits3000; `tools/nb4_deep_projection.py`),
`tools/nb4_folds_progress.py` (printed 2026-12-12 14:00 local; reads the run files; an estimate). Decision D58.

**Test folds:** A = train 2014–2017, test 2018–2019 (17,520 hours); B = train 2014–2019, test 2020–2022 (26,304).
Universe (buildings, D43): A = the yearly fold 2018's, B = 2020's (same training years; checked identical):

| variable | A | B |
|---|---|---|
| Electricity | 143 | 146 |
| Cooling | 100 | 102 |
| Heat | 64 | 65 |
| PV | 46 | 46 |

Present in V0 (Cooling, Heat): A 89 and 44, B 91 and 45; every other version and variable: the whole universe.

**CPU hours left at the relaunch (8 threads; LightGBM V0–V2 seeds 0–1):** lower = fits at the development refit times
(machine running nothing else); upper = fits as measured in the fold run (some alongside other jobs, 1.5–2.3 × slower).

| family | lower | upper |
|---|---|---|
| LightGBM V0–V2 | 23.3 | 31.7 |
| Ridge | 3.3 | 3.3 |
| naives | < 0.1 | < 0.1 |
| LightGBM V3 control | 4.7 | 5.9 |
| all | 31.3 | 40.9 |

With seeds 0–2 it would have been 43.2–57.0 h (above the author's 36 h, so seeds 0–1, D58 item 3).

**Deep test folds (GPU-hours, Colab T4; 5 seeds; Electricity and Cooling, buildings and aggregates, V0–V2):** 8.91 at
1,000 steps (N-HiTS h = 1 2.62, N-HiTS day-ahead 1.70, PatchTST day-ahead 4.59); the yearly folds were 21.38. With
N-HiTS at 3,000 steps: 16.56 (upper bound; D55 measured 2.99 × the 1,000-step GPU time, F41). Weight storage (D56): 360 units, about 4.5 GB.

## NB4 — D55 deep budget check: N-HiTS 1,000 vs 3,000 steps (development fold, selection year)

Source: `results/nb4_forecast/deep_budget/` (`notebooks/NB4_deep_budget.ipynb`, run by the author on a Colab Tesla T4,
pulled 2026-12-12 with `tools/nb4_deep_budget_pull.py --zip … --notebook …`; `scores.csv`, `gaps.csv`, `fits.csv`,
`report.json`). Label: **selection year** (2017 selected the configurations and stops both N-HiTS, restored best
check, and LightGBM, best iteration). Each group's selected configuration, V0–V2, seeds 0–2; the 1,000-step arm is the
development loop's refits of the same seeds (so its medians, seeds 0–2, differ slightly from the development report's
N-HiTS rows, seeds 0–4). Median over series (scope V0V1V2; MASE, all cells, guide scale) per seed, then the mean over
seeds. Finding F41.

**Checks:** 18 of 18 fits, all on a Tesla T4, 3,000 steps, the loop's configurations, bundle and deep.py hashes equal;
the 1,000-step medians equal `dev/scores_seed.csv` (36 rows, |difference| ≤ 5.6e-17).

| group | set | steps | V0 | V1 | V2 | V1 − V0 | V2 − V0 |
|---|---|---|---|---|---|---|---|
| Cooling buildings, day-ahead (83 series) | E^meas | 1,000 | 0.5455 | 0.5709 | 0.5699 | +0.0255 | +0.0244 |
| | | 3,000 | 0.4981 | 0.5154 | 0.5170 | +0.0172 | +0.0189 |
| | E^all | 1,000 | 0.5470 | 0.5804 | 0.5761 | +0.0334 | +0.0291 |
| | | 3,000 | 0.4998 | 0.5209 | 0.5199 | +0.0210 | +0.0200 |
| Electricity buildings, h = 1 (139 series) | E^meas | 1,000 | 0.4023 | 0.3998 | 0.3986 | −0.0025 | −0.0037 |
| | | 3,000 | 0.3819 | 0.3806 | 0.3798 | −0.0013 | −0.0021 |
| | E^all | 1,000 | 0.4040 | 0.4038 | 0.4000 | −0.0001 | −0.0039 |
| | | 3,000 | 0.3815 | 0.3874 | 0.3809 | +0.0059 | −0.0005 |

- Seed s.d. of the medians: Cooling 0.0052–0.0091, Electricity 0.0003–0.0025.
- 1,000 → 3,000 steps: Cooling medians −0.047 to −0.060 (−8.6 to −10.3 %), Electricity −0.016 to −0.023 (−4.1 to
  −5.6 %). Cooling's V1 − V0 and V2 − V0 gaps shrink by 22–37 % and stay positive; Electricity's stay within ±0.006.
- Against LightGBM (development fold, mean over seeds 0–2 of the per-seed medians, same scope): Cooling day-ahead
  N-HiTS − LightGBM +0.052 to +0.082 at 1,000 steps, +0.005 to +0.022 at 3,000 (LightGBM still lower in all 6 rows);
  Electricity h = 1 +0.006 to +0.013 at 1,000, −0.006 to −0.013 at 3,000 (N-HiTS lower in all 6 rows).

| arm | fits | GPU-h (Colab T4) | still improving at the last check | best at the last check | restored step (median, min) |
|---|---|---|---|---|---|
| 1,000 steps | 18 | 0.94 (Cooling 0.26, Electricity 0.68) | 16 (Cooling 7 of 9, Electricity 9 of 9) | 16 | 1,000, 900 |
| 3,000 steps | 18 | 2.82 (Cooling 0.83, Electricity 1.99) | 10 (5 of 9, 5 of 9) | 8 | 2,900, 2,200 |

Still improving = validation-loss slope over the last 100 steps < 0 (`deep.budget_stats`). GPU time × 2.99.
