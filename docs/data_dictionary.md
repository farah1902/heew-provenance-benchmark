# Data dictionary

Every output file and column. Add a row whenever a file is created.

| File | Columns | Description | Written by |
|---|---|---|---|
| `results/audit/imputation_mask.npz` | keys `E`, `PV`, `C`, `H`: int8 arrays (147, 78,888), rows BN001…BN147, columns hours 2014-01-01 00:00 … 2022-12-31 23:00 | provenance code per cell: 0 unchanged, 1 filled from empty, 2 filled from −0.01 code, 3 replaced value, 4 deleted to −1, 5 placeholder over empty, 6 placeholder over code | `src/audit/a05_imputation.py` |
| `results/audit/imputation_mask_summary.csv` | file, variable, counts per code, filled_total, filled share, filled per year | one row per building × metered variable | `src/audit/a05_imputation.py` |
| `results/audit/region_filled_share_hourly.csv.gz` | hourly share of each region/community series that comes from filled cells | Eq. 4 of the guide, per hour | `src/audit/a05_imputation.py` |
| `results/audit/per_building_summary.csv` | one row per file (153), all per-file audit metrics | built after a05b | `src/audit/a10_per_building.py` |
| `results/audit/out/sec*.md`, `sec*.json`, `sec*_*.csv` | per-section tables and numbers of the audit report | inputs of `a11_build_report.py` | `src/audit/a01`–`a09`, `a05c` |
| `results/audit/paper/table1_transcribed.csv`, `table4_ranges.csv` | paper Table 1 (load codes, PV ticks) and Table 4 ranges | PV ticks transcribed by eye from the page image | `src/audit/a_paper_tables.py` |
| `results/audit/repro_check.json` | hash, sec5_1, report_tables | P3 gate check against `docs/HEEW_audit.md` | `tools/check_audit_repro.py` |
| `results/audit/cache/` (git-ignored) | `{cleaned,raw}_{E,PV,C,H,TE,GHG}.npy` (152, 78,888) float64; weather pickles; file/column/time tables; `zip_sha256.txt` | numeric cache of every CSV, ≈ 1.1 GB | `src/audit/a00_build_cache.py` |
| `results/audit/HEEW_audit.md` | — | the audit report rebuilt from this repository (compare with `docs/HEEW_audit.md`) | `src/audit/a11_build_report.py` |
| `results/audit/out/sec5_repro*.json/csv` | per file × column: n_diff, n_diff_gt_0.0015, max_abs_diff | re-run of the authors' code vs published files | `src/audit/a05b_run_authors_code.py` |
| `results/nb1_provenance/provenance_codes.npz` | keys `E`, `PV`, `C`, `H`: int8 (147, 78,888) | provenance code 0–6 per building cell (identical to `results/audit/imputation_mask.npz`) | NB1 §1 (`src/provenance.py`) |
| `results/nb1_provenance/fill_labels.npz` | keys `E`, `PV`, `C`, `H`: int8 (147, 78,888) | cleaning step that produced each cell: 0 kept, 1–4 fill from ±1/24/168/720 h, 5 random draw, 6 leading −1, 7 all-empty column −1, 8 all-zero column −1 | NB1 §2 (`src/tcca.py`) |
| `results/nb1_provenance/tcca_columns.csv` | file, variable, theta, n_outlier, raw_valid, raw_max, one count per label | one row per building × metered variable (588) | NB1 §2 |
| `results/nb1_provenance/fill_methods.csv` | variable, code, code_name, label, label_name, cells | crosstab of provenance code × cleaning step | NB1 §2 |
| `results/nb1_provenance/tcca_mechanisms.csv` | variable, filled_cells, filled_by_neighbour_pair, filled_by_random_draw, random_draw_pct_of_filled, theta0_columns_with_positive_raw, deleted_cells, deleted_positive_cells, deleted_positive_by_zero_column_rule, deleted_positive_by_random_draw_of_minus1, random_draws_that_wrote_minus1, columns_with_random_minus1, deleted_files | how synthetic and deleted cells arise (F13, F14) | NB1 §2b |
| `results/nb1_provenance/zero_flags.npz` | keys `E`, `PV`, `C`, `H`: bit-packed bool (152, 9,861), `np.unpackbits(..., axis=1)[:, :78888]` | flag Z per cell, rows in ENTITIES order (Total, CN01–04, BN001–147) | NB1 §3 |
| `results/nb1_provenance/zero_runs.csv` | start (hour index), hours, file, variable, start_time, end_time | one row per Z run (all 152 files) | NB1 §3 |
| `results/nb1_provenance/phi_hourly.npz` | keys `<series>\|<var>` (series Total, CN01–CN04; var E, PV, C, H): float32 (78,888,) | hourly curated share φ (Eq. 4) | NB1 §4 |
| `results/nb1_provenance/curated_share_by_year.csv` | series, variable, year, filled_share_pct, deleted_share_pct | φ pooled by year; deleted share (methods.md) | NB1 §4 |
| `results/nb1_provenance/weather_flags.csv` | time, filled_<column> (7), any_filled, impossible_TTdRH0, impossible_P0, impossible (0/1) | only hours with a filled or impossible cell | NB1 §5 |
| `results/nb1_provenance/tab2_typology.csv` | code, type, family, level, unit, Electricity, PV, Cooling, Heat, weather, example | Tab 2 | NB1 §6 |
| `results/nb1_provenance/deleted_columns.csv` | file, variable, deleted_positive_h, raw_max, theta, zero_column_rule | columns with deleted positive readings (Cooling, Heat) | NB1 §10 |
| `results/nb1_provenance/episodes.csv` | id, episode, type, cells, numbers, check | episode catalogue K1–K8 (guide §10) | NB1 §10 |
| `results/nb1_provenance/summary.json` | versions, runtime, archive hash, gate checks, code counts, zero runs, weather, φ table, mechanisms, K1 window, K4 check | NB1 gate record | NB1 §11 |
| `results/nb1_provenance/figures/` | `fig1_provenance_heatmap`, `fig2_curated_share`, `fig3_episodes` (`.png` 300 dpi, `.pdf`) | Fig 1–3 | NB1 §7–9 |
| `data/interim/heew_{raw,published}_energy.npz/.json` (git-ignored) | `E`, `PV`, `C`, `H`, `TE`, `GHG`: float64 (152, 78,888); JSON: archive SHA-256, non-numeric cells per file | parsed-array cache | `src/heew_io.py` |
| `results/nb2_versions/campus_gap_flags.npz` | `G`, `B`: bool (78,888,); `n_active`, `n_missing`: int16 (78,888,) | campus-wide gap hours and boundary hours (Eq. 3b, D15), per hour | NB2 §1 (`src/provenance.py::campus_gap_flags`) |
| `results/nb2_versions/gap_episodes.csv` | episode, start, end, hours, n_active, missing_min, missing_max, region_phi_min_pct, B_hours, n_B | one row per run of G hours | NB2 §1 |
| `results/nb2_versions/gap_boundary_hours.csv` | time, n_active, n_missing, missing_share, G, B, valid_raw_sum_kW, published_total_kW | the 27 G or B hours | NB2 §1 |
| `results/nb2_versions/drop_check.csv` | time, valid_raw_sum_kW, same_hour_week_before_kW, drop_pct, hour_before_kW, hour_after_kW, published_total_kW, n_missing, n_active, B | hours with > 50 % drop of the valid raw Electricity sum vs one week earlier and G = 0, largest drop first (information only) | NB2 §2 |
| `results/nb2_versions/summary_part1.json` | versions, runtime, checks, counts, episodes, sensitivity, drop-check top 10 | NB2 part 1 record | NB2 §3 |
