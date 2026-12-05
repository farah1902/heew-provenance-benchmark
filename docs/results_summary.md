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

Source: `results/nb2_versions/` (NB2 re-run after D28, 2026-12-05). All 71 checks in `summary.json` are true; 47 unit
tests pass (`unit_tests.txt`; 12 of them test the NB3 modules). Rebuild from the archive: 102 of 102 arrays identical
(`rebuild_check.json`). Only V3 changed with D28; numbers from earlier runs are in git history, F23, F24 and F28.

| Quantity | Value | Source |
|---|---|---|
| Campus-dip hours C (Eq. 3c, D19: not at G hours) | 17 h (the D17 rule without the G exclusion gives 23 h, 6 of them G hours) | `c_hours.csv`, `summary.json` |
| C hours: share of active buildings dipping > 50 % vs a week earlier | 39.7–95.8 % (median 90.6 %) | `c_hours.csv` |
| Truth cells at G hours (removed by D19) | E 77; PV 26; C 44; H 11 (all in the 6 G hours that were C hours before D19) | `versions_counts_buildings.csv` (`truth_removed_by_G`) |
| Truth cells M = 1 (same in V0, V1, V2; unchanged by D19) | E 10,793,710; PV 3,489,761; C 6,817,722; H 3,429,639 | `versions_counts_buildings.csv` |
| Truth cells with a value in V3 (C-BDG2, D23, D28) | E 10,755,130; PV 3,426,091; C 6,792,676; H 3,406,746 | `versions_counts_buildings.csv` |
| Building cells flagged G / B / C (installed cells, V1–V3) | E 2,758 / 1,136 / 2,388; PV 874 / 368 / 782; C 1,924 / 788 / 1,655; H 1,326 / 552 / 1,173 | `versions_counts_buildings.csv` |
| EX members (D20) | C 11; H 25; E 0; PV 0 (names in `ex_members.csv`) | `ex_members.csv` |
| V1 aggregate hours missing, Total / CN01 / CN02 / CN03 / CN04 | E 63,657 / 14,557 / 33,036 / 55,593 / 27,610; PV 59,582 / 464 / 7,747 / 41,487 / 27,898; C 31,077 / 177 / 14,188 / 23,262 / 1,936; H 2,294 / 43 / 45 / 2,294 / 0 (H CN04 not installed in every hour) | `versions_counts_aggregates.csv` |
| V2 aggregate hours missing | 39 or 40 for every variable and aggregate (H CN04 not installed in every hour) | `versions_counts_aggregates.csv` |
| V2 aggregate hours with completeness < 1 (Total) | E 23,088; PV 66; C 31,038; H 2,260 | `versions_counts_aggregates.csv` |
| V3 aggregate hours missing, Total / CN01 / CN02 / CN03 / CN04 (D23, D28) | E 68,036 / 15,150 / 38,456 / 59,992 / 31,686; PV 62,627 / 2,009 / 8,687 / 46,169 / 29,449; C 42,406 / 180 / 19,957 / 33,174 / 8,624; H 22,752 / 150 / 1,622 / 22,244 / 0 | `versions_counts_aggregates.csv` |
| Same 50 % rule on V3, cells (variable × aggregate × fold) that differ from V1 | 9 of 120: E CN02 dev, E CN03 2018, PV CN03 2022, C CN02 dev, C CN03 2018, 2019 and 2020, C Total 2021 and 2022 (all pass in V1, fail in V3; C CN03 2020 is new with D28) | `v3_aggregate_folds.csv`, `v1_aggregate_folds.csv` |
| Aggregate truth hours (Magg), Total / CN01 / CN02 / CN03 / CN04 | E 12,856 / 64,329 / 45,437 / 19,855 / 47,856; PV 13,118 / 78,424 / 70,308 / 37,261 / 37,100; C 30,154 / 78,711 / 50,464 / 45,187 / 69,026; H 45,630 / 56,462 / 78,740 / 45,684 / 0 | `versions_counts_aggregates.csv` |
| V1 fold rule (D20): aggregates that pass, dev / test 2018 / 2019 / 2020 / 2021 / 2022 | E: CN01, CN02, CN04 in every fold, plus CN03 in test 2018; PV: CN01–CN03 (dev, 2018), CN01–CN04 (2019–2022); C: CN01, CN02, CN04 (dev), CN01–CN04 (2018–2020), Total + CN01–CN04 (2021, 2022); H: Total, CN02, CN03 (dev–2019), plus CN01 (2020–2022) | `v1_aggregate_folds.csv` |
| V1 present share, Electricity Total / PV Total, over the folds | 20.6–29.7 % / 26.7–33.2 % (never pass) | `v1_aggregate_folds.csv` |
| V2 cells filled by us (R6) | E 1,118; PV 206; C 4,838; H 212 | `versions_counts_buildings.csv` |
| R5 cells removed (V2) | 7 (1 sentinel, 1 spike, 5 BN078 Heat cells; all 7 are code 3, none is truth) | `r5_outliers.csv` |
| V3 (C-BDG2, D23, D28) cells removed: S-H-ESD (buildings) / beyond V1 / truth cells | E 51,606 (93) / 44,034 / 38,580; PV 70,732 (45) / 65,487 / 63,670; C 60,617 (67) / 42,594 / 25,046; H 67,709 (58) / 40,000 / 22,893 | `v3_removals.csv` |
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

## NB3 — injection smoke test, development seed 100 (D27, D29)

Source: `results/nb3_injection/` (NB3 run 2026-12-05; 50 checks true; runtime 30 min). Seeds run: [100]; test seeds run: none. Injection years 2014–2017. **One seed: provisional.**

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
## VRR reference cells on HEEW (D31)

Source: `results/evaluation_sets/vrr_reference_counts.csv` (`tools/evaluation_sets.py`, 2026-12-05). Reference cells =
M = 1 or code 3, minus R5 cells, minus G/B/C hours (before injection).

| Variable | All years: reference cells (M = 1 / code 3) | 2014–2017: reference cells (M = 1 / code 3) |
|---|---|---|
| Electricity | 10,808,805 (10,793,710 / 15,095) | 4,711,731 (4,703,842 / 7,889) |
| PV | 3,504,903 (3,489,761 / 15,142) | 1,570,743 (1,564,773 / 5,970) |
| Cooling | 6,861,806 (6,817,722 / 44,084) | 2,895,340 (2,876,164 / 19,176) |
| Heat | 3,484,322 (3,429,639 / 54,683) | 1,517,306 (1,500,236 / 17,070) |
