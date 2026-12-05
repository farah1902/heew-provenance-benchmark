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

## NB2 part 2 — flag C, data versions V0–V3 (D15, D17, D18)

Source: `results/nb2_versions/` (NB2, 2026-12-05). All 45 checks in `summary.json` are true; 25 unit tests pass
(`unit_tests.txt`). Rebuild from the archive: `rebuild_check.json`.

| Quantity | Value | Source |
|---|---|---|
| Campus-dip hours C (Eq. 3c) | 23 h: 17 outside G, 6 G hours at episode edges | `c_hours.csv` |
| C hours outside G: share of active buildings dipping > 50 % vs a week earlier | 39.7–95.8 % (median 90.6 %) | `c_hours.csv` |
| Truth cells M = 1 (same in V0, V1, V2) | E 10,793,710; PV 3,489,761; C 6,817,722; H 3,429,639 | `versions_counts_buildings.csv` |
| Truth cells with a value in V3 | E 10,721,389; PV 3,407,934; C 6,039,613; H 2,439,452 | `versions_counts_buildings.csv` |
| Building cells flagged B / C (installed cells, V1–V3) | E 1,136 / 3,248; PV 368 / 1,058; C 788 / 2,253; H 552 / 1,589 | `versions_counts_buildings.csv` |
| V1 aggregate hours missing, Total / CN01 / CN02 / CN03 / CN04 | E 63,657 / 14,557 / 33,036 / 55,593 / 27,610; PV 59,582 / 464 / 7,748 / 41,487 / 27,898; C 78,888 / 177 / 14,188 / 78,888 / 1,936; H 78,888 / 43 / 45 / 78,888 / 78,888 | `versions_counts_aggregates.csv` |
| V2 aggregate hours missing | 44 for every variable and aggregate, except H CN01 42 and H CN04 78,888 | `versions_counts_aggregates.csv` |
| V2 aggregate hours with completeness < 1 (Total) | E 23,083; PV 61; C 78,844; H 78,844 | `versions_counts_aggregates.csv` |
| V3 aggregate hours missing, Total | E 70,193; PV 65,758; C 78,888; H 78,888 | `versions_counts_aggregates.csv` |
| Aggregate truth hours (Magg), Total / CN01 / CN02 / CN03 / CN04 | E 12,856 / 64,329 / 45,437 / 19,855 / 47,856; PV 13,118 / 78,424 / 70,308 / 37,261 / 37,100; C 0 / 78,711 / 50,464 / 0 / 69,026; H 0 / 56,462 / 78,740 / 0 / 0 | `versions_counts_aggregates.csv` |
| V2 cells filled by us (R6) | E 1,118; PV 206; C 4,838; H 212 | `versions_counts_buildings.csv` |
| R5 cells removed (V2) | 7 (1 sentinel, 1 spike, 5 BN078 Heat cells) | `r5_outliers.csv` |
| V3 removals beyond V1: zero runs ≥ 24 h / S-H-ESD | E 636 / 76,993; PV 15,322 / 67,769; C 755,994 / 30,168; H 973,856 / 21,413 | `v3_removals.csv` |
| Weather missing hours per column: V1 / V2 | 187 / 106–114 (V2 fills 81–88) | `versions_counts_weather.csv` |

