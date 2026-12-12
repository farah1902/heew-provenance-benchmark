# Decisions

One entry per decision, numbered D01, D02, … in order. Numbers are never reused or renumbered. An entry that changes
`docs/research_guide.md` is tagged **[guide deviation]**.

Template:
```markdown
### D<n> — <decision in one line> [<area>, <step>]
- **Request or reason:** <who asked, or what forced it (date)>.
- **Change:** <what was done, with file and function names>.
- **Alternatives considered:** <and why they were rejected, with evidence>.
- **Evidence:** <numbers, file paths>. **Code:** <location>.
```

---

### D01 — Topic: how dataset curation changes forecasting benchmarks (Idea 1) [scope, P1]
- **Request or reason:** P1 topic choice by the author, recorded in `docs/research_guide.md` §1 (v1.0, 2026-12-04).
- **Change:** the paper measures the effect of HEEW's own cleaning on forecasting accuracy and model rankings
  (contributions C1–C5 in guide §1).
- **Alternatives considered:** Idea 2, hierarchical forecasting under COVID; Idea 3, carbon-aware cooling. Both are
  kept for follow-up papers (guide §4).
- **Evidence:** the raw files and the authors' code reproduce the published files exactly (F01), which gives an exact
  cell-level provenance record; pattern-based detection cannot replace it (F10).

### D02 — Build every data version from the raw files; use the published files only as V0 [data, P1]
- **Request or reason:** `docs/HEEW_verdict.md` (conditional GO, 2026-12-02): do not use the published cleaned files
  as they are.
- **Change:** versions V1–V3 and HEEW-R are built from `raw data/` (guide §7). The published `cleaned data/` is
  version V0 only.
- **Alternatives considered:** starting from the published files and patching them. Rejected: real readings were
  deleted to −1 there (F05) and peaks were overwritten (F04), so the information is gone from those files.
- **Evidence:** `docs/HEEW_audit.md` §5.1, §5.2.

### D03 — The provenance mask is the exact raw/published diff, not a pattern-based guess [method, P1]
- **Request or reason:** guide §2 and §5.
- **Change:** codes 0–6 come cell by cell from raw vs published values (audit §5; `src/audit/a05_imputation.py`).
- **Alternatives considered:** detecting filled cells from their signatures (equal neighbours, linear segments).
  Rejected: precision 0.08–0.53 and recall 0.42–0.56 against the exact mask (F10).
- **Evidence:** `docs/HEEW_audit.md` §5.7.

### D04 — Emission and Total Energy are not forecasting targets [scope, P1]
- **Request or reason:** guide §8.
- **Change:** both columns are excluded as targets; they appear only in descriptive statistics.
- **Alternatives considered:** forecasting them like the metered loads. Rejected: both are deterministic functions of
  the metered columns (F08), so they add no information.
- **Evidence:** `docs/HEEW_audit.md` §7.1–7.2 (Total Energy fits 147 of 147 buildings within 0.001 mmBTU; Emission
  fits 147 of 147 within 0.001 t).

### D05 — Target scope in two tiers [scope, P1]
- **Request or reason:** guide §8 (targets and scope).
- **Change:** Tier A (all models): Electricity (146 BN, 4 CN, region) and Cooling (BN with data, 4 CN, region).
  Tier B (classical, LightGBM and naive models only): Heat (45 BN, CN03, region) and PV (46 BN, CN03). CN04 PV and
  CN02 PV appear only in RQ1 descriptive statistics.
- **Alternatives considered:** every series with every model. Rejected for compute and because heat and PV carry
  little measured signal at several levels (audit §6.4).
- **Evidence:** `docs/HEEW_audit.md` §3 (claim 7), §6.4.

### D06 — Missing inputs are filled for inputs only, with a mask channel; targets are never filled [method, P1]
- **Request or reason:** guide §7 ("Model inputs with missing values").
- **Change:** LightGBM uses NaN natively. Deep models get seasonal-naive-filled inputs plus a binary mask channel, and
  their loss is masked to measured targets (M = 1).
- **Alternatives considered:** filling targets. Rejected: that would re-create the evaluation contamination the paper
  measures.

### D07 — Splits: development fold 2017; test folds 2018–2022, expanding window [evaluation, P1]
- **Request or reason:** guide §8 (splits).
- **Change:** tune only on train 2014–2016 / validate 2017 (20 configurations per model). Test each year Y in
  2018–2022 with training on 2014 to Y−1.
- **Alternatives considered:** a single test year. Rejected: filled Electricity cells concentrate in 2021–2022 while
  PV and Cooling filled cells are mostly earlier (audit §5.3), so one year would hide part of the effect.
- **Superseded (test folds) by D58 (2026-12-12):** two test folds, A (train 2014–2017, test 2018–2019) and B (train
  2014–2019, test 2020–2022), scored per fold and per test year; the development fold is unchanged.

### D08 — Test folds and test seeds are run once [evaluation, P1]
- **Request or reason:** playbook rule 4; guide §8 and §11.
- **Change:** test folds (2018–2022) and injection test seeds (0–9) are run once, after the design is frozen.
- **Status:** *to be completed when spent* (date, commit, what was run).

### D09 — Repository layout, data handling and the audit port [infrastructure, P3]
- **Request or reason:** author's P3 request (2026-12-04): set up `heew-provenance-benchmark/` with the playbook
  layout, port the audit scripts into `src/audit/`, commit and push after each step.
- **Change:** own git repository (private GitHub remote `farah1902/heew-provenance-benchmark`), layout of playbook §5.
  Raw data, the HEEW paper PDF and the authors' code clone are git-ignored and rebuilt by `tools/get_data.py`, which
  checks the archive's SHA-256.
- **Alternatives considered:** committing the raw archive (244 MB). Rejected: guide §14 says the raw HEEW files are
  not redistributed; the hash pins the version instead.
- **Code:** `.gitignore`, `CLAUDE.md`.

### D10 — The audit scripts are ported with path changes only [infrastructure, P3]
- **Request or reason:** author's P3 request (2026-12-04): port the audit scripts into `src/audit/` and confirm they
  reproduce the audit's hash and §5.1 counts (guide §17, P3 gate).
- **Change:** the 16 scripts of the P0 `audit/` folder are copied to `src/audit/`. Changes: (1) `common.py` paths now
  point to `data/raw/` (archive and extracted folders), `data/external/` (authors' code, paper PDF) and
  `results/audit/` (outputs); `SRC` is the scripts folder; (2) prose paths in the generated report say
  `results/audit/…` and `src/audit/…`; (3) `a11` writes `results/audit/HEEW_audit.md` (the reference copy in
  `docs/` is never overwritten); (4) `a05b` stores its work folder and step folders relative to the repository so no
  local path reaches committed results, and `a05c` resolves it against the repository; (5) line endings normalised to
  LF; (6) `a05b` writes its comparison CSVs to `OUT` (it had a script-relative `out/` path the first port missed; the
  first a05b run failed at that write, after the authors' scripts had finished). No computation was changed.
- **Alternatives considered:** rewriting the audit as modules now. Rejected for P3: the gate is reproduction, and a
  rewrite would need its own verification. Modules come in P4 (`src/provenance.py`).
- **Evidence:** `tools/check_audit_repro.py` → `results/audit/repro_check.json` (F11). **Code:** `src/audit/`,
  `tools/get_data.py`, `tools/check_audit_repro.py`.

### D11 — Licences: HEEW-R may be released under CC BY 4.0; BDG2 version still to choose [licences, P3]
- **Request or reason:** author's P3 request (2026-12-04) and guide §14/§18 ("check HEEW and BDG2 licences in P3").
- **Change:** `docs/licences.md` records each licence with its source. HEEW data: CC BY 4.0 (figshare API, article
  28425647 v1). HEEW code: MIT (LICENSE in commit 3d8575f). BDG2: CC BY-SA on GitHub (LICENSE file; GitHub API
  `NOASSERTION`) but CC BY 4.0 on the Zenodo v1.0 release (10.5281/zenodo.3887306).
- **Consequence:** the guide §14 plan holds for HEEW: derived files under CC BY 4.0 with attribution and a statement
  of changes; raw HEEW files not redistributed. **Open for the author before NB6:** pin BDG2 to the Zenodo v1.0
  archive (CC BY 4.0) or to the GitHub copy (ShareAlike would apply to released derived BDG2 files).
- **Evidence:** `docs/licences.md`.

### D12 — BDG2 is pinned to the Zenodo v1.0 release (CC BY 4.0) [data, P4]
- **Request or reason:** author's decision on the open point of D11 (2026-12-05): "use Zenodo v1.0 for BDG2".
- **Change:** the transfer study (NB6) uses `buds-lab/building-data-genome-project-2-v1.0.zip` from
  10.5281/zenodo.3887306 (595,266,464 bytes, MD5 `44393dc4cf61e84dec105e955368c890`, Zenodo API 2026-12-05). The
  fetcher is added to `tools/get_data.py` in NB6 and checks size and MD5.
- **Alternatives considered:** the GitHub copy (CC BY-SA LICENSE file); rejected by the author.
- **Evidence:** `docs/licences.md`.

### D13 — NB1 builds provenance from modules, with fixed definitions for the flags, figures and episodes [method, P4]
- **Request or reason:** author's request (2026-12-05): "start P4/NB1"; guide §5, §10, §16, §17.
- **Change:**
  1. The audit's mask logic moves to `src/provenance.py::mask_codes` (same rule as `src/audit/a05_imputation.py`;
     identical in every cell). Loading is in `src/heew_io.py`, with a parsed-array cache in `data/interim/` keyed by
     the archive's SHA-256.
  2. Flag Z (Eq. 3) is computed on the published values of all 152 series with L_Z = 24 h for all four metered
     variables; as the guide says, it is a flag only for Cooling and Heat. Tab 2 counts Z cells on the 147 building
     files (the audit's §3.4 counts all 152 files).
  3. Flag A uses Eq. 4 per aggregate (Total, CN01–CN04). Its yearly *deleted share* is
     Σ raw > 0 of the code-4 member cells / (Σ |published| of the members + that deleted sum).
  4. Flag W: `filled` = raw empty and published present; `impossible` = T, Td and RH all 0, or pressure 0.
  5. Fig 1 colours a building-day by the most severe family in it: D > S > Q (zero run on a code-0 cell) > M > P.
  6. Fig 2 uses one log axis for all panels; zero years are not drawn.
  7. Episode windows: **K1** = the run of hours with region Electricity φ > 0.5 that contains the longest run of
     hours where every building is raw-empty. **K2** = all other hours with φ > 0.5. **K4** = BN106, BN037 and
     BN082 Cooling, as in guide §10. **K6** = every −1 inside the active span of an Electricity column.
  8. All NB1 outputs go to `results/nb1_provenance/`. The catalogue is `results/nb1_provenance/episodes.csv`, not
     the `results/catalogue/episodes.csv` that guide §10 names. **[guide deviation, path only]**
- **Alternatives considered:**
  - For K1, the 14 h in which all 147 buildings are raw-empty. Rejected: the region series is 100 % synthetic for
    15 h (F15), and this window matches the audit's φ > 50 % list (19 h = K1 15 + K2 4).
  - For Fig 2, a linear axis. Rejected: CN04 Heat (100 %) squeezed every other line to the baseline.
- **Evidence:** `results/nb1_provenance/summary.json` (gate checks). **Code:** `tools/make_nb1_provenance.py`,
  `src/heew_io.py`, `src/provenance.py`.

### D14 — The HEEW cleaning (TCCA) is re-implemented as a module and used as the C-HEEW cleaner and cell labeller [method, P4]
- **Request or reason:** guide §10 K1 asks which fill offsets were used. Guide §11 needs the HEEW cleaner as a
  treatment that can be applied to injected gaps. The authors' scripts work on whole folders, so they cannot be
  applied to a single series.
- **Change:** `src/tcca.py::tcca_column` follows `energy_data_cleaning.py` (commit 3d8575f) step by step: codes
  ≤ −0.01 become NaN; an all-NaN column becomes −1; a leading NaN run becomes −1; θ = 5 · Q75 (numpy linear
  percentile over the non-NaN cells, the −1 cells included); cells > θ become NaN; NaN cells are filled in time order
  from the first ±1/24/168/720 h pair with both values present, the mean rounded to 3 decimals; otherwise one value
  is drawn from the column's non-NaN cells with pandas `Series.sample(1, random_state=77)`; a column that is
  all-close to 0 becomes −1. The aggregation script's final `round(3)` is `published_value()`. Each cell gets a label
  (kept, fill offset, random draw, or which −1 rule).
- **Alternatives considered:** calling the authors' scripts on one-column folders. Rejected: slower, and gives no
  per-cell label. The authors' scripts stay the reference (F01).
- **Evidence:** 0 differing cells against the published building values for all four variables (147 × 78,888 each;
  F12). **Code:** `src/tcca.py`; NB1 §2.

### D15 — Boundary-hour flag B: hours next to campus-wide gaps are kept but are not truth [guide deviation] [method, NB2]
- **Request or reason:** author's decision (2026-12-05), from F15 (the author called it "D14"; that number was
  already taken, so it is recorded as D15). The hours next to the K1 gap carry readings that the exact mask calls
  measured but that look partial: at 18:00 the valid sum fell from 22,178 to 5,353 kW, and 19 zeros were kept at
  09:00.
- **Change:**
  1. **Campus-wide gap hour.** At least 50 % of the active buildings are raw-missing in Electricity, where
     raw-missing means empty or a code ≤ −0.01.
  2. **Boundary hour B.** Any hour within ±1 h of a campus-wide gap hour that is not itself a gap hour.
  3. **At B hours,** every building cell (all metered variables) stays in the files with flag B and is excluded
     from the truth set. Eq. 2 becomes M = 1[m = 0] · (1 − Z) · (1 − B).
  4. **In V1 and V2,** the aggregates (CN01–CN04, Total) are set to missing at B hours.
  5. No attempt is made to identify individual partial readings.
  6. Guide §5 and §10 are corrected on K1: all 147 buildings are empty in 14 of the 15 h, not in all 15 (F15).
- **Active building (author's decision, 2026-12-05, added after the review of NB2 part 1):** a building is
  *active* at hour t when t falls between its first and last valid raw Electricity reading (−0.01 < r < 10⁷).
  Missing cells inside that span count as missing. Buildings outside their span are not counted. (This was first
  an implementation choice; the G and B counts are the same with two other definitions, F19.)
- **Guide changes:** §5 (row B, K1 example, truth rule), §6 (Eq. 2, new Eq. 3b), §10 (K1 row) in v1.1; §7 (the
  V1/V2 aggregate rule in the data-version table; B cells out of E^meas) in v1.2, at the author's request of
  2026-12-05.
- **Alternatives considered:**
  - Identifying partial readings one by one (e.g. a drop rule). Rejected by the author; a drop check is reported
    for information only (NB2 §2).
  - Defining active buildings from published values (not −1). Not used, because it depends on the cleaning being
    studied.
- **Evidence:** F15; NB2 §1–2 (`results/nb2_versions/`). **Code:** `src/provenance.py::campus_gap_flags`.

### D16 — Filled cells are split by fill method for RQ2; H1 is restricted to interpolated fills and H1b is added [guide deviation] [analysis, NB5]
- **Request or reason:** author's decision (2026-12-05), from F13 (the author called it "D15"; renumbered because
  D-numbers are never reused). About 40 % of filled cells are random draws, not interpolations, and random draws
  are expected to behave differently.
- **Change:**
  1. E^fill is split into three groups with `results/nb1_provenance/fill_labels.npz`:
     - (a) interpolated from ±1 h (label 1);
     - (b) interpolated from ±24/168/720 h (labels 2–4);
     - (c) random draw (label 5).
  2. The matched ratio R (Eq. 9) is reported for each group and for all filled cells together.
  3. H1 (guide §2) now applies to interpolated fills (groups a and b): R < 1.
  4. New **H1b:** random-draw cells (group c) have R > 1. *Falsified if* the 95 % CI of R includes 1 or lies below
     it.
- **Alternatives considered:** keeping one E^fill set. Rejected: it would average two cell types with opposite
  expected effects.
- **Evidence:** F13 (`results/nb1_provenance/tcca_mechanisms.csv`). **Code:** to come in NB5.

### D17 — Campus-dip flag C: one-hour dips of the campus electricity sum are kept but are not truth [guide deviation] [method, NB2]
- **Request or reason:** author's decision (2026-12-05), from the drop check (F20). Several hours far from any gap
  show the valid raw Electricity sum falling by more than half for one hour, with the hours before and after at
  normal level and no building missing.
- **Change:**
  1. **Flag C.** Hour t gets C when both hold: (a) the region's valid raw Electricity sum S_t (Eq. 1; empty cells,
     codes and −1 left out) is more than 50 % below the same hour one week earlier, S_t < 0.5 · S_{t−168}; (b) it is
     more than 50 % below the larger of the valid sums at t−1 and t+1, S_t < 0.5 · max(S_{t−1}, S_{t+1}). Hours
     already flagged B are not flagged C (guide Eq. 3c).
  2. **Effect, as for B:** building cells at C hours (all metered variables) stay in the files with flag C and leave
     the truth set; Eq. 2 becomes M = 1[m = 0] · (1 − Z) · (1 − B) · (1 − C). Aggregates are missing at C hours in
     V1, V2 and V3. V0 stays exactly as published.
  3. **Wording:** C hours are *questionable* (a recording artefact or a real outage), never "wrong".
  4. **Evidence, not a gate:** `results/nb2_versions/c_hours.csv` gives, for each C hour, the share of active
     buildings whose own value is more than 50 % below their same hour one week earlier.
  5. **Sensitivity (NB5):** the main results are reported with and without the B and C exclusions.
- **Guide changes (v1.2):** §5 (row C, truth rule), §6 (Eq. 2, new Eq. 3c), §7 (data-version and evaluation-set
  tables).
- **Superseded by D19 (2026-12-05): C is not assigned to G hours.** Original note: the rule has no condition on campus-wide gap hours G. Six of the 23 C
  hours are G hours at the edges of gap episodes (F21). Excluding G hours would be a one-line change.
- **Alternatives considered:** a per-building drop rule. Not used: D15 rules out identifying individual partial
  readings; the per-building share is reported as evidence only.
- **Evidence:** F20, F21; `results/nb2_versions/c_hours.csv`. **Code:** `src/provenance.py::campus_dip_flags`.

### D18 — How V0–V3 and HEEW-R are built: definitions the guide leaves open [method, NB2]
- **Request or reason:** author's request (2026-12-05): build V0–V3 and HEEW-R as in guide §7 (R1–R8, flags Z, B,
  C). The points below are not fixed by §7; each is our reading, reported for review with the counts (F23).
- **Change:**
  1. **Files.** `src/versions.py::build_all` builds everything from the archive files alone (codes, Z, NI, G, B, C
     and M are recomputed and checked against NB1). One file per version and variable in `data/versions/`
     (git-ignored): `value` (float64, 152 × 78,888, ENTITIES order) and `status` per cell (0 present, 1 missing,
     2 not installed, 3 filled by us). Flags in `data/versions/flags/`. The SHA-256 of every array is in
     `results/nb2_versions/versions_manifest.json`; `tools/rebuild_versions.py` rebuilds and compares (gate).
  2. **Z** is NB1's flag (Eq. 3, published values, L_Z = 24 h). It removes cells from the truth set and from V1 for
     Electricity and PV. For Cooling and Heat it is a flag only (Eq. 3 defaults). PV is not named in Eq. 3 or R4; we
     treat it like Electricity, because a PV zero run of ≥ 24 h covers daylight hours. In V2 the Z cells keep their
     value with the flag (R4); in V1 they are NaN (§7).
  3. **NI (R2)** is computed once from raw validity (Eq. 1) and used in V1–V3: the leading run before the first
     valid raw reading, or the whole column. Trailing runs stay *missing* (Electricity only: BN037 443 h, BN053
     79 h). In V0, NI = the published −1 cells.
  4. **Code 4** cells (readings HEEW deleted) are NaN in V1, V2 and V3 ("code 4 history", §7). They are scored only
     as E^del, against the raw value.
  5. **(Superseded in part by D20: EX members are left out; truth for aggregates also excludes G.)** **V1 aggregates:** "every member is measured" is read as "every member has a value in V1" (not NaN), or is NI.
     Missing otherwise and at B and C hours. This makes most V1 aggregate hours missing (F23). Truth for
     aggregates (`Magg`): every member M = 1 or NI, not all NI, and not a B or C hour.
  6. **R5** threshold: 10 × the p99.9 of the series' *positive valid raw* readings, not of its M = 1 cells. In columns
     where HEEW's Q75 is 0, the M = 1 cells are only zeros, so an M = 1 basis would remove every positive reading.
     Removed cells are listed in `r5_outliers.csv` for the eye check.
  7. **R6** fills any missing (not NI) run of ≤ 3 h that has a value on both sides, code-4 cells included; B, C and
     Z cells can be the end points. **R7:** aggregate = sum of the members with a value (measured or filled by us);
     completeness = Σ w over measured members / Σ w over installed members, with w = the member's mean valid raw
     reading (a fixed weight, so a member with deleted readings still counts as incomplete).
  8. **(Superseded by D22: V3 = C-BDG2.)** **V3** starts from V1. Zero runs of ≥ 24 h anywhere (all four variables, as §7 says) become NaN; then S-H-ESD
     per series and calendar year on the non-NaN values (NaN rows dropped first, as BDG2's `na.omit`), with
     `max_anoms = 0.02` and `direction = 'both'` from BDG2's notebook 05 (F22), alpha = 0.05, period = 24 h, STL
     with a periodic seasonal and robust fitting (the S-H-ESD package's call, as we understand it; not yet checked
     against its source, to do in NB6). The periodic STL is computed in closed form and matches statsmodels' STL to
     about 1e-5 (unit test). V3 aggregates use the V1 rule, so they are missing at B hours as well as at C hours.
  9. **Weather:** V0 published; V1 and V3 raw, no fill; V2 rule R8 on all seven columns (impossible values →
     missing; gaps ≤ 3 h interpolated; `Pressure` → `StationPressure`).
  10. **Not in the versions:** Total Energy and Emission (derived; D04).
- **Alternatives considered:**
  - Treating a column whose valid readings were all deleted (code 4) as NI in V1. Not used: those are real readings
    (F14); calling them "not installed" would hide them. It would bring Cooling and Heat aggregates back (F23).
  - Following BDG2's code instead of the §7 text for V3 (every Electricity zero → NaN; > 24 h runs). Left to the
    author (F22).
- **Evidence:** NB2 §5–8 (`results/nb2_versions/summary.json`). **Code:** `src/versions.py`, `tests/test_versions.py`,
  `tools/rebuild_versions.py`.

### D19 — Campus-wide gap hours G leave the truth set; flag C is not assigned to G hours [guide deviation] [method, NB2]
- **Request or reason:** author's decision (2026-12-05), after the review of NB2 (F21: 6 of the 23 C hours were G
  hours, where C only removed the few buildings that still had a reading).
- **Change:**
  1. A campus-wide gap hour G (D15 definition, Eq. 3b) is excluded from the truth set for every building cell:
     M = 1[m = 0] · (1 − Z) · (1 − G) · (1 − B) · (1 − C) (Eq. 2).
  2. Flag C is not assigned to G hours (Eq. 3c gains G_t = 0). C is recomputed: 17 hours (F21).
  3. Aggregates: unchanged in V1–V3 (missing at B and C hours; at G hours they are already missing in V1 and V3,
     because most members have no value). Aggregate truth Magg excludes G hours (D20).
- **Count:** truth cells removed by G, per variable, in `results/nb2_versions/versions_counts_buildings.csv`
  (`truth_removed_by_G`; F21).
- **Guide changes (v1.3):** §5 (row G, truth rule, row C), §6 (Eq. 2, Eq. 3c), §7 (evaluation-set table).
- **Evidence:** F21; `results/nb2_versions/c_hours.csv`, `summary.json`. **Code:** `src/provenance.py::campus_dip_flags`
  (argument G), `src/versions.py::hourly_flags`, `build_variable`.

### D20 — Excluded members (EX) in aggregates; the V1 aggregate fold rule [guide deviation] [method, NB2, NB4]
- **Request or reason:** author's decision (2026-12-05), after F23 (V1 and V3 aggregates missing in most or all hours
  because of columns whose readings HEEW deleted).
- **Change:**
  1. **EX** = a building whose column is entirely −1 in V0 although its raw data have valid readings (whole-column
     code-4 deletions; F14). EX buildings are left out of the aggregate sum and of the membership check in V1, V2 and
     V3, as they already are in V0. Code-4 cells inside a column that keeps other readings stay NaN and still make the
     V1/V3 aggregate missing.
  2. EX readings are still scored at building level (E^del).
  3. **Aggregate truth Magg** stays strict: every non-EX member has M = 1 or is NI, not all members are NI, and the
     hour is not G, B or C.
  4. **V1 fold rule:** an aggregate enters the V1 training arm of a fold only if at least 50 % of its training-period
     hours are present in V1 (dev fold: 2014–2016; test fold Y: 2014 to Y − 1). Otherwise V1 is used at building
     level only for that aggregate in that fold. The aggregates that pass, per fold, are in
     `results/nb2_versions/v1_aggregate_folds.csv` (F24).
- **Readings (ours, reported for review):**
  - "Not all members are NI" is read over the non-EX members (an aggregate whose only installed members are EX has
    no truth hour).
  - V2 (R7) also runs over the non-EX members: the sum and the completeness weights leave EX out.
  - In the fold rule, "hours" are all hours of the training years (a leap year has 8,784); "present" is V1 status
    *present* (B and C hours count as not present).
- **Guide changes (v1.3):** §5 (row EX), §7 (V1, V2, V3 rows; evaluation sets: Magg, E^del).
- **Evidence:** F24; `ex_members.csv`, `v1_aggregate_folds.csv`, `versions_counts_aggregates.csv`.
  **Code:** `src/versions.py::excluded_members`, `aggregate_rows`, `v1_aggregate_folds`, `FOLDS`.
- **Amended by D47 (2026-12-06):** code 4 cells keep their valid raw reading in V1–V3, and a code 4 cell with its
  value counts as present in the membership check (item 1). At building level V1–V3 keep the EX columns' valid raw
  readings, scored as E^del-col (item 2). EX members stay out of every aggregate. The fold-rule table is recomputed.

### D21 — R5 keeps its rule; no exceptions after the eye check [method, NB2]
- **Request or reason:** author's decision (2026-12-05) on the 5 BN078 Heat cells (2021-07-02 10:00–14:00) flagged
  by R5 (F23).
- **Change:** none to the rule. The 5 cells are removed in V2 as R5 says. No exceptions are made after the eye check.
- **Note:** the 5 cells are HEEW code 3 cells (replaced values), not truth cells (F23). R5 therefore does not change
  the truth set.
- **Guide changes:** none.
- **Evidence:** `results/nb2_versions/r5_outliers.csv` (column `code_m`).

### D22 — V3 = BDG2's cleaning as coded (C-BDG2), checked against BDG2's released files [guide deviation] [method, NB2, NB6]
- **Superseded in part by D23 (no zero rules), D24 (MAD guard) and D25 (how the gate is checked).**
- **Request or reason:** author's decision (2026-12-05), from F22 (BDG2's code differs from the guide's description).
- **Change:**
  1. V3 follows BDG2's notebooks (Zenodo v1.0, D12; notebooks 05 and 10) exactly:
     - every Electricity zero → NaN;
     - zero runs on the other meters as coded: `cnt > 24` with BDG2's counting (cnt = run length − 1; the whole run
       is removed; a run that reaches the last row keeps its last zero);
     - S-H-ESD as `ad_ts(df, max_anoms = 0.02, direction = 'both')`, detected on the raw data (`na.omit` first), as
       in BDG2's code, ported from the R package source (AnomalyDetection, hrbrmstr fork, commit 27bd9d0): period
       from the last two timestamps (24 for hourly data), one pass over the whole series (longterm = FALSE),
       periodic robust STL, median/MAD, two-sided generalized ESD with alpha = 0.05, ties to the earliest time;
       every raw 9999 in the meter file is also removed (`removeAnoms` marks outliers with 9999);
     - values are removed, never filled.
  2. One code path for V3 and the NB6 C-BDG2 cleaner: `src/cbdg2.py::clean_matrix`.
  3. **New gate before NB4:** run our C-BDG2 on BDG2's raw meters and compare with BDG2's released cleaned meters
     (`tools/check_cbdg2.py`, `tools/diagnose_cbdg2.py`; F25).
- **Readings (ours, reported for review):**
  - HEEW input: the valid raw values (Eq. 1; empty cells, −0.01 codes and sentinels > 10⁷ are NaN, as missing
    readings are NaN in BDG2's raw files). PV, Cooling and Heat use the zero-run rule (BDG2's solar, chilledwater and
    hotwater meters). S-H-ESD runs once per building column over 2014–2022 (replaces D18 item 8's per-year runs).
  - V3 = V1 with the C-BDG2 removals added (V1's NaN cells stay NaN). Aggregates as in V1 (D20).
- **Gate result (F25):** the release matches BDG2's outlier-only output (`_cleaned1`) for all 8 meters; our C-BDG2
  agrees on 99.76–100 % of the cells with a raw value and finds 97.3–100 % of the release's removals, but removes
  up to 12.6 % more cells than the release (Electricity 2.6 %, Cooling 7.3 %). The main cause is 140 columns the release did not clean at all, which cannot
  be explained from the release. **Agreement is not near total in the removal sets: stopped for the author's review
  before NB4.**
- **Guide changes (v1.3):** §7 (V3 row).
- **Evidence:** F22, F25; `results/cbdg2_check/`. **Code:** `src/cbdg2.py`, `tools/check_cbdg2.py`,
  `tools/diagnose_cbdg2.py`, `tests/test_versions.py` (class CBDG2).

### D23 — C-BDG2 and V3 follow BDG2's released cleaning: S-H-ESD outliers only [guide deviation] [method, NB2, NB3, NB6]
- **Request or reason:** author's decision (2026-12-05), after F25: the released cleaned files match BDG2's
  outlier-only output (`_cleaned1`).
- **Change:**
  1. C-BDG2 = S-H-ESD outlier removal only: `ad_ts(max_anoms = 0.02, direction = 'both')` on the raw values, as
     ported in D22; removed values become NaN; nothing is filled. No zero rules (no Electricity-zero rule, no
     zero-run rule).
  2. V3 is rebuilt with this cleaner (V1 plus the C-BDG2 removals). The same code is the NB3 and NB6 cleaner.
  3. Guide §3 is corrected: BDG2's released cleaned files remove S-H-ESD outliers only and keep zeros; its cleaning
     notebook (notebook 10) also removes zeros, which the release does not show (F26).
- **Kept from D22:** every raw value equal to 9999 is also removed. This is part of the code that wrote the released
  output (`removeAnoms`), not a zero rule. HEEW has no raw 9999 reading in the building files used (not checked
  separately; any such cell is listed in `v3_removals.csv` as an S-H-ESD removal).
- **Guide changes (v1.4):** §3 (BDG2 versions), §7 (V3 row), §11 (C-BDG2 row in the cleaner table; a consequence of
  item 1).
- **Evidence:** F25, F26. **Code:** `src/cbdg2.py::clean_matrix` (the documented zero rules stay in the module as
  `electricity_zeros` and `zero_gaps`, used only by `tools/check_cbdg2.py` to document the difference).

### D24 — Deterministic guard for near-constant columns in S-H-ESD [guide deviation] [method, NB2, NB3, NB6] — superseded
- **Status: superseded by [D28](#d28)** (author, 2026-12-05). The guard is removed from the code; this entry is kept
  as the record of what was run in commit 6864053 (F28).
- **Request or reason:** author's decision (2026-12-05), after F25 cause 2 (MAD at rounding level).
- **Change:** before the ESD, the S-H-ESD residual (x − seasonal − median) is rounded to the column's reading
  precision q (the smallest non-zero difference between distinct values of the column's non-NaN readings): r_q =
  round(r / q) · q. If the MAD of r_q is 0, the column gets no outliers. A column with a single distinct value gets
  none. Applied in C-BDG2 everywhere (BDG2 check, V3, NB3, NB6).
- **Counts:** the number of HEEW and BDG2 columns the guard affects is reported in F25 (update) and
  `results/nb2_versions/v3_removals.csv`.
- **Guide changes (v1.4):** §7 (V3 row).
- **Code:** `src/cbdg2.py::mad_guard`, `ad_ts`.

### D25 — How the C-BDG2 gate is checked [guide deviation] [evaluation, NB2]
- **Request or reason:** author's decision (2026-12-05), after F25.
- **Change:**
  1. The 140 columns that BDG2's release left uncleaned (F25 cause 1) are a feature of the release. They are listed
     in `results/cbdg2_check/release_uncleaned_columns.csv` (frozen from F25 before the rerun) and excluded from the
     implementation check. C-BDG2 as a treatment still runs on every column.
  2. **Gate, stated before the rerun**, on the columns the release cleaned (all columns except those 140):
     - at least 99.5 % of the cells with a raw value agree with the release;
     - at least 97 % of the release's removals are found by us.
  3. Remaining differences are listed by cause.
- **Reading (ours):** the two thresholds are applied to each of BDG2's 8 meter types and to all meters pooled; the gate
  passes when every meter type passes. Both are reported.
- **Result (2026-12-05): the gate fails** (7 of 8 meter types; pooled: 99.81 % of cells agree, 79.96 % of the
  release's removals found). The cause is the D24 guard (F28). Stopped for the author's review; NB3 not started.
- **Guide changes (v1.4):** §7 (V3 row).
- **Code:** `tools/check_cbdg2.py`, `tools/diagnose_cbdg2.py`.

### D26 — Region totals in the V1 arm: the 50 % rule stays; at region level V0 vs V2 on Magg [guide deviation] [evaluation, NB4]
- **Request or reason:** author's decision (2026-12-05), after F24: the Electricity and PV region totals fail the V1
  50 % rule (D20) in every fold.
- **Change:** the rule stays. At region level the training comparison is V0 vs V2, scored on the aggregate truth
  hours (Magg = 1).
- **Reading (ours):** where a region total passes the rule in a fold (Cooling in test 2021 and 2022; Heat in every
  fold; F24), V1 is also trained there, as D20 allows; V0 vs V2 on Magg is the comparison reported for every region
  total.
- **Finding:** F27 (a fully measured Electricity region total exists in 12,856 of 78,888 h).
- **Guide changes (v1.4):** §7 (V1 row).

### D27 — NB3 injection design (accepted with the choices of [D29](#d29)) [method, NB3]
- **Status (2026-12-05):** accepted by the author with the choices of D29, which replace item 4's independent masks
  and settle the open points below.
- **Earlier status:** proposed 2026-12-05 for the author's review. The code is drafted and unit-tested (`src/injection.py`,
  `src/cleaners.py`, `tests/test_injection.py`, `tools/make_nb3_injection.py`) but **not run**: NB3 was to start only
  if the C-BDG2 gate and the NB2 gate both pass, and the C-BDG2 gate failed (F28). No seed has been run.
- **Proposed choices (guide §11 leaves them open):**
  1. **Building gap:** an interior run of raw-missing cells (empty or ≤ −0.01) between the building's first and last
     valid raw reading of the variable. Leading runs are "not installed"; trailing runs are not bounded by readings.
  2. **Campus-wide episode** of a variable: the G rule of D15 applied to that variable (≥ 50 % of active buildings
     raw-missing). **p_sim** = campus-wide episodes / (campus-wide episodes + building gaps that touch no
     campus-wide hour), i.e. a share of gap events.
  3. **Target groups:** the four communities CN01–CN04 (disjoint; union = region). Source stretches = maximal runs of
     Magg = 1 for the community; eligible cells = members with M = 1 there. The region's own stretches are too short
     (Electricity: 683 runs, median 12 h; computed in this session from `data/versions/flags/`, to be written
     by NB3 §2) for the empirical gap lengths.
  4. **Sampling:** per (seed, variable, community, rate), a seeded NumPy generator draws events until rate × eligible
     cells are injected; with probability p_sim a simultaneous event (length from the campus-wide episode lengths, all
     eligible members), otherwise one member, a length from the building gap lengths and a uniform start where it
     fits; no overlap; a length that fits nowhere is redrawn and counted. Masks at different rates are independent.
  5. **Cleaners:** C0 (none); C-lin (R6-style linear fill of NaN runs ≤ 3 h); C-snaive (t − 168 k for the smallest
     k with a value, else t + 168 k); C-HEEW (`tcca_column`, D14, on the raw values with codes); C-BDG2
     (`cbdg2.clean_matrix`, D23–D24). Inputs: the valid raw values with the injected cells emptied.
  6. **Fill error:** Eq. 13 with the scale of Eq. 7 (mean |r_t − r_{t−168}| over the building's M = 1 pairs in
     2014–2016; all years if none); coverage = share of injected cells filled. **False-outlier rate** (replaced by the VRR, [D31](#d31)): share of the
     M = 1 cells that are not injected and that the cleaner deletes or replaces.
- **Open for the author:** whether injection may use test-year hours (2018–2022) with development seeds; nested or
  independent masks across rates; the hard cases of §11 (peaks, holidays, season edges) are not yet drafted.

<a id="d28"></a>
### D28 — C-BDG2 has no MAD guard: D24 superseded [guide deviation] [method, NB2, NB3, NB6]
- **Request or reason:** author's decision (2026-12-05) on F28, option (b).
- **Change:** the D24 guard is removed from C-BDG2 everywhere (one code path, `src/cbdg2.py`: the BDG2 check, V3, NB3
  and NB6). Near-constant columns are cleaned as in R: the ESD runs on their residual, up to the 2 % cap. D24 is kept,
  marked superseded.
- **Why (author):** C-BDG2 must reproduce BDG2's released cleaning. Without the guard our port matches the release on
  the cleaned columns where the guard did not apply: 99.9998 % of cells, 99.992 % of removals (F28).
- **Residual (documented, not changed):** rounding sensitivity on near-constant columns. A column is *at rounding
  level* when its S-H-ESD residual, rounded to the column's reading precision (smallest non-zero difference between
  distinct values), has MAD 0 (the former D24 condition). There the ESD runs on rounding noise, so which cells it
  removes depends on the last bits of the arithmetic. Its size (columns, extra and missed cells) is reported by
  `tools/check_cbdg2.py` (`gate_by_column_kind.csv`; `summary.json` → `residual_D28_cleaned_columns`) and per HEEW
  variable in `results/nb2_versions/v3_removals.csv`.
- **Numeric path (pinned, so the result is deterministic on our side):** float64 throughout; the closed-form
  periodic robust STL (`versions.stl_periodic`); the ESD with numpy median/MAD and `scipy.stats.t.ppf`; each column
  on its own (serial and parallel runs give the same cells; unit test `test_numeric_path_is_deterministic`); package
  versions in `results/cbdg2_check/summary.json` (`numeric_path`) and the NB2 manifest. Agreement with R's own
  floating-point path on rounding-level columns is not guaranteed; that is the residual above.
- **Gate:** D25 unchanged and rerun as stated (cleaned columns; ≥ 99.5 % of cells with a raw value agree, ≥ 97 % of
  the release's removals found; per meter type and pooled).
- **Guide changes (v1.5):** §7 (V3 row), §11 (C-BDG2 row).
- **Code:** `src/cbdg2.py` (`_ad_ts`, `rounding_level`, `clean_matrix`), `src/versions.py` (V3 stores
  `shesd_rounding_level`, `shesd_at_cap` instead of `shesd_guard`), `tools/check_cbdg2.py`, `tools/diagnose_cbdg2.py`,
  `tools/make_nb2_versions.py`, `tests/test_versions.py`.
- **Result (2026-12-05): the D25 gate passes** on every meter type and pooled (99.994 % of cells with a raw value
  agree; 99.868 % of the release's removals found; `results/cbdg2_check/gate.csv`). Residual on the 315 cleaned
  rounding-level columns: 21 columns differ, 2,225 extra and 570 missed cells (of 91,073 release removals); on the
  other 2,598 cleaned columns: 16 columns, 38 extra and 30 missed cells (`summary.json`).

<a id="d29"></a>
### D29 — NB3 design: D27 accepted with nested masks, development years only, hard-case tags and common-cell fill error [guide deviation] [method, NB3]
- **Request or reason:** author's decision (2026-12-05) on D27.
- **a. Nested masks.** For each (seed, variable, community): the 0.5 % mask ⊂ the 2 % mask ⊂ the 8 % mask.
  *Implementation (ours):* one event sequence per (seed, variable, community) is drawn until 8 % of the eligible
  cells are injected; the 0.5 % and 2 % masks are its shortest prefixes that reach 0.5 % and 2 % of the eligible
  cells. Replaces D27 item 4's independent masks.
- **b. Years.** Development seeds 100–104 inject only in 2014–2017: the eligible cells are restricted to those years
  and the rates apply to them. Test seeds 0–9 (not run now) use 2014–2022.
- **c. Hard cases are tags on each injected gap**, not a separate placement. A *gap* is one contiguous injected run
  in one building column; a simultaneous event gives one gap per member column it covers (our reading). Tags (not
  exclusive; a gap can have none):
  - *peak*: the gap covers the building's highest hour of a calendar day it touches (highest true value among that
    day's M = 1 hours of the building; our reading);
  - *holiday*: an hour of the gap falls on a US federal holiday (pandas `USFederalHolidayCalendar`, 2014–2022). This
    is the guide's own fallback (§8: ASU academic calendar if obtainable, otherwise US federal holidays); the ASU
    calendar is not in the repo;
  - *season edge*: an hour of the gap falls in March, April, October or November.
  Fill error and gap counts are reported per tag. Targeted placement is used only if a tag has fewer than 200 gaps
  per seed (replaced by the pooled rule of [D33](#d33)); that is decided on the development seeds and recorded then (not yet: only seed 100 is run).
  *Seed 100 (2026-12-05):* holiday has fewer than 200 gaps at 0.5 % and 2 % for every variable (7–147); peak and
  season edge have ≥ 266 everywhere (F30). Decision pending seeds 101–104.
- **d. Fill error on common cells** (extended by [D32](#d32): this set is main result A). FE (Eq. 13) is reported on the injected cells filled by every filling cleaner
  (C-lin, C-snaive, C-HEEW) whose building has a scale; coverage (share of injected cells filled) per cleaner
  separately. C0 and C-BDG2 do not fill: only their false-outlier rate (now the VRR, [D31](#d31)) and removals are
  reported.
- **Smoke test scope (author):** one development seed (100); all four variables, the four communities, the three
  rates and the five cleaners. Seeds 101–104 and test seeds 0–9 are not run.
- **Guide changes (v1.5):** §11 (nested masks, development years, hard cases as tags, common-cell FE).
- **Code:** `src/injection.py` (`inject_nested`, `gap_runs`, `hard_case_tags`), `tools/make_nb3_injection.py`.

<a id="d30"></a>
### D30 — Evaluation set E^rep (replaced readings) and H2 split into (a) and (b) [guide deviation] [evaluation, NB4, NB5]
- **Request or reason:** author's decision (2026-12-05).
- **Change:**
  - **E^rep** = HEEW code-3 cells (valid raw readings that HEEW replaced) minus the cells R5 removes, scored against
    the raw value. Scored only for models trained on V1 or V2, like E^del. Reported separately; never pooled into
    E^meas.
  - **Aggregates, through the members** (our reading, built like Magg of D20): an aggregate hour is in E^rep when
    every non-EX member is M = 1, E^rep or not installed, at least one member is E^rep, and the hour is not G, B or
    C. Truth = the sum of the members' raw values.
  - **H2** (guide §2): models trained on V0 under-predict, compared with models trained on V1 or V2, (a) the top 1 %
    of M = 1 cells and (b) the E^rep cells. Both are tested; (b) is the direct test of the replaced peaks.
- **Open point for the author (settled by [D34](#d34), 2026-12-06: every training version is scored on E^rep and E^del
  against raw values):** H2(b) needs V0-trained models scored on E^rep, but E^rep is
  "scored only for models trained on V1 or V2, like E^del". The guide keeps both statements; NB4/NB5 need one rule
  before any model is scored. (The same tension exists for E^del: "scored only for models trained on V1 or V2" in
  §7, "MAE on E^del" under the effect of training on V0 in §12.)
- **Information (not used to define the set):** as stated, E^rep keeps cells at G, B or C hours and Z cells:
  E 1 / 12, PV 1 / 244, C 3 / 153, H 2 / 2,183 cells (G/B/C hours / Z). No E^rep cell is in an EX building. No
  code-3 cell has a negative raw value (R3); the one code-3 sentinel (E) is among the R5 cells.
- **Counts (`results/evaluation_sets/`; `tools/evaluation_sets.py`):** building cells: E 15,096 (of 15,098 code-3
  cells; 2 removed by R5; 14 buildings), PV 15,143 (0; 3 buildings), C 44,087 (0; 38 buildings), H 54,685 (5; 23
  buildings); 129,011 in all (the audit's 129,018 replaced readings minus the 7 R5 cells). Aggregate hours
  (Total / CN01 / CN02 / CN03 / CN04): E 2,380 / 2 / 415 / 3,447 / 3,422; PV 6,254 / 0 / 832 / 140 / 14,134;
  C 17,657 / 0 / 14,236 / 10,439 / 7,926; H 30,959 / 3 / 103 / 30,905 / 0. Per year: `erep_by_year.csv`.
- **Guide changes (v1.6):** §2 (H2), §7 (evaluation-set table), §12 (effect of training on V0).
- **Code:** `src/versions.py` (`rep_cells`, `rep_aggregate_hours`), `tools/evaluation_sets.py`,
  `tests/test_versions.py` (`EvaluationSets`).
<a id="d31"></a>
### D31 — The valid-reading removal rate (VRR) replaces the false-outlier rate [guide deviation] [evaluation, NB3, NB6]
- **Request or reason:** author's decision (2026-12-05) on F30 (C-HEEW's false-outlier rate is near 0 by
  construction on HEEW, because M = 1 cells are the cells HEEW's own cleaning left unchanged).
- **Change:**
  - **Name and definition:** valid-reading removal rate (VRR) = the share of reference cells that a cleaner deletes
    or replaces.
  - **Reference cells** = the valid raw readings: M = 1 ∪ code 3, minus the cells R5 removes, minus G, B and C hours
    (`src/versions.py::reference_cells`). In NB3 the injected cells are also left out (they are empty in the
    cleaner's input; our reading).
  - Applied to every cleaner, on HEEW (NB3) and BDG2 (NB6). Reported in total and split into M = 1 and code-3 cells.
    On HEEW the code-3 part is where C-HEEW's own replacements fall, so it can judge C-HEEW there.
  - **Wording:** the removed readings are "valid raw readings removed", never "false" or "wrong".
  - **BDG2 (NB6, not yet built):** BDG2 has no provenance codes. How its reference cells are defined (the M = 1 /
    code-3 split has no direct analogue there) is set when NB6 is built.
- **Reference cells on HEEW (`results/evaluation_sets/vrr_reference_counts.csv`; before injection), all years / of
  them code 3:** E 10,808,805 / 15,095; PV 3,504,903 / 15,142; C 6,861,806 / 44,084; H 3,484,322 / 54,683. In
  2014–2017: E 4,711,731 / 7,889; PV 1,570,743 / 5,970; C 2,895,340 / 19,176; H 1,517,306 / 17,070. (Code-3 part = E^rep
  minus the E^rep cells at G/B/C hours.)
- **Earlier documents:** D27 item 6, D29d and F30 used "false-outlier rate" (M = 1 cells only); kept as written, with
  a pointer here.
- **Guide changes (v1.6):** §11 (measurements), §12 (fill quality), §16 (Fig 7), §17 (NB3 gate).
- **Code:** `src/versions.py::reference_cells` (unit test `test_reference_cells`), `tools/evaluation_sets.py`
  (reference counts), `tools/make_nb3_injection.py` (VRR per cleaner, with the split).
<a id="d32"></a>
### D32 — Fill error as main results A (short gaps) and B (all gaps), on all cells and truth > 0, PV daytime; realised rates [guide deviation] [evaluation, NB3]
- **Request or reason:** author's decision (2026-12-05) on F30 (the common cells of D29d lie only in gaps ≤ 3 h).
- **Change:**
  - **Main result A (short gaps):** C-lin vs C-snaive vs C-HEEW on the cells all three filled (D29d's set), bins
    1 h and 2–3 h.
  - **Main result B (all gaps):** C-snaive vs C-HEEW on the cells both filled, bins 1, 2–3, 4–24 and > 24 h. (The
    smoke run's information rows, `snaive_heew_info`, become this main result.)
  - Each on **all cells** and on **cells with truth > 0** (needed for PV and Heat); **PV also on daytime cells**.
  - Only buildings with an FE scale (Eq. 7), as before. Per seed: FE mean and median; pooled: mean and s.d. over the
    seeds of the per-seed values. Coverage per cleaner.
  - The **realised injected rate** (injected / eligible cells) is reported per rate level, next to the nominal rate
    (per seed; mean, s.d., min, max over seeds).
- **PV daytime: the measured-PV climatology** (one of the two options offered; our choice): daytime = the (month,
  hour) pairs where ≥ 50 % of the M = 1 PV cells of 2014–2016 are > 0. Reasons (computed in this session from the NB2
  flags and the raw PV data): about 18 % of the measured PV readings between 21:00 and 04:00 are > 0, so "truth > 0"
  does not remove the night; and the hours with mostly positive readings shift with the season, from 07–17 in
  November–December to 05–19 in May–July. A fixed 06–18 window would include 06:00 in November–February, when fewer
  than half the readings are > 0, and leave out 19:00 in April–August, when more than half are. Only training years of
  the development fold are used. Written to `results/nb3_injection/pv_daytime.csv`. The guide's PV daytime nMAE
  (Eq. 7) does not define daytime either; using the same climatology there is proposed, not decided (decided by [D35](#d35), 2026-12-06).
- **Guide changes (v1.6):** §11 (measurements), §12 (fill quality).
- **Code:** `tools/make_nb3_injection.py` (§3 PV daytime, §6 `score`, §7 pooling); outputs `dev_fill_error.csv`,
  `dev_pooled_fill_error.csv`, `dev_fill_error_by_tag.csv`, `dev_pooled_fill_error_by_tag.csv`,
  `dev_pooled_injection.csv`, `pv_daytime.csv`.
<a id="d33"></a>
### D33 — Holiday tag: targeted placement only where the pooled development-seed count is below 200 [method, NB3]
- **Request or reason:** author's decision (2026-12-05), stated before seeds 101–104 were run.
- **Rule (author):** pool the holiday-tagged gaps over the five development seeds. A (variable, rate) pair with ≥ 200
  pooled holiday gaps gets no targeted placement. Otherwise targeted placement is added for the holiday tag only,
  decided on the development seeds and recorded here. Replaces D29c's "fewer than 200 gaps per seed".
- **Targeted placement (our design; `src/injection.py::inject_targeted`):**
  - Only for the pairs below 200. For each seed, extra gaps are added to a **copy** of the main mask until the seed
    has 40 holiday gaps (40 × 5 seeds = 200; the same per-seed rule would apply to the test seeds).
  - Each extra gap is a building gap: community drawn in proportion to its eligible cells, member uniform, length
    from the empirical building-gap lengths, start uniform among the positions where the member is eligible for the
    whole length (2014–2017 for development seeds), the gap covers at least one holiday hour, and it neither overlaps
    nor touches an injected cell, so each extra event is exactly one holiday gap. No simultaneous events. Own random
    stream: `SeedSequence([seed, variable index, 10 + rate index])`.
  - The copy is used only for the holiday tag's fill error (filling cleaners C-lin, C-snaive, C-HEEW; main results A
    and B) and gap counts (`placement = holiday_targeted`). The main masks, their rates and every other result are
    unchanged.
  - **Alternatives considered:** biasing the main event sequence toward holidays (would change the main masks at
    every rate, through the nesting, and over-represent holidays in the pooled fill error); a holiday-only matrix
    without the main mask (would not be at the stated contamination rate).
- **Decision:** computed by NB3 §5 from the masks of seeds 100–104 (`dev_holiday_decision.csv`); see the result
  below.
- **Guide changes (v1.6):** §11 (hard cases).
- **Code:** `src/injection.py` (`inject_targeted`, `mask_from_gaps`, `HOLIDAY_GAPS_POOLED_MIN`,
  `HOLIDAY_GAPS_PER_SEED`), `tests/test_injection.py` (`TargetedHoliday`), `tools/make_nb3_injection.py` (§5, §6).
- **Result (NB3 run 2026-12-05, seeds 100–104; `dev_holiday_decision.csv`, `dev_holiday_targeted.csv`):**
  pooled holiday gaps at 0.5 % / 2 % / 8 %: E 119 / 538 / 2,394; PV 165 / 676 / 3,080; C 174 / 541 / 1,983;
  H 192 / 554 / 2,893. **Targeted placement at 0.5 % for all four variables; none at 2 % and 8 %.** After targeting,
  pooled holiday gaps at 0.5 %: E 200, PV 263, C 237, H 257 (each seed ≥ 40); the targeted matrices are at
  0.503–0.854 % of the eligible cells. The mask-only count made before the run gave the same pooled numbers.
<a id="d34"></a>
### D34 — Every model is scored on E^rep and E^del against the raw value, whatever its training version [guide deviation] [evaluation, NB4, NB5]
- **Request or reason:** author's decision (2026-12-06) on the open point of D30.
- **Change:** every model, whatever its training version (V0, V1, V2, V3), is scored on E^rep and on E^del against the
  raw value, never against published values. The guide's "scored only for models trained on V1 or V2" is removed
  (§7 table, rows E^del and E^rep; §12; H2(b)). H2(b) therefore compares V0- with V1/V2-trained models on the same
  E^rep cells and raw truth.
- **Supersedes:** the open point of D30; the E^del row of guide §7 (v1.0–v1.6).
- **Guide changes (v1.7):** §2 (H2b), §7 (evaluation-set table), §12 (effect of training on V0).
- **Code:** `src/forecast.py::mase_table`; `tools/make_nb4_forecast.py` (D38; first used in the NB4 smoke test).
- **Amended by D43 (2026-12-06):** E^del is split into E^del-cell (scored for every version, as here) and E^del-col
  (EX columns, scored for V1-, V2- and V3-trained models only).
- **Amended by D47 (2026-12-06):** V1–V3 hold the EX columns, so E^del-col is scored for V1-, V2- and V3-trained
  models; for V0 it is reported as "no series, not forecastable" with cell and building counts.
- **Amended by D48 (2026-12-06):** E^del-col is reported as coverage first; its accuracy (V1–V3) is scored only on the
  cells with a positive raw reading, with the cell count.
<a id="d35"></a>
### D35 — One PV daytime definition: the NB3 climatology also defines daytime for the PV nMAE (Eq. 7) [guide deviation] [evaluation, NB3, NB4, NB5]
- **Request or reason:** author's decision (2026-12-06) on the proposal in D32.
- **Change:** daytime = the (month, hour) pairs where ≥ 50 % of the 2014–2016 M = 1 PV cells are > 0. This one
  definition is used for the NB3 fill error on PV daytime cells (D32) and for the PV daytime nMAE of Eq. 7 (NB4,
  NB5). The table is `results/nb3_injection/pv_daytime.csv` (written by NB3 §3; 12, 12, 13, 14, 15, 15, 15, 14, 13,
  13, 11, 11 daytime hours per day for January … December). It uses training years of the development fold only.
- **Guide changes (v1.7):** §6 (Eq. 7), §11 (measurements), §12 (point accuracy).
- **Code:** NB3 §3 (`pv_daytime.csv`); NB4 reads the same file.
- **Amended by D48 (2026-12-06):** the daytime nMAE stays PV's headline row; MASE on all cells (night included) is
  PV's secondary row, labelled "includes night zeros" (D48 c, as amended by the author).
<a id="d36"></a>
### D36 — NB3 settings 1–14 frozen before the test seeds; result B split by C-HEEW fill method [guide deviation] [method, evaluation, NB3]
- **Request or reason:** author's decision (2026-12-06) on the settings listed after the development seeds (13 items,
  methods.md), plus a 14th.
- **Change:** the NB3 settings 1–13 are confirmed and frozen, with:
  14. Main result B is also split by C-HEEW's fill method for each injected cell: interpolated ±1 h (TCCA label 1);
      interpolated ±24/168/720 h (labels 2–4); random draw (label 5); −1 = deleted (any cell whose C-HEEW output is
      −1). Per gap-length bin: the share of the injected cells (buildings with a scale) in each group, and the fill
      error of C-snaive and C-HEEW on the result-B cells of the group (−1 cells have no C-HEEW fill; for them the
      C-snaive error on the whole group is reported).
  No NB3 setting may change after the test seeds are run (D37). The test phase uses the D33 result (holiday targeted
  placement at 0.5 % for E, PV, C and H) as frozen, not recomputed from the test seeds.
- **Interpretation note (methods.md):** C-HEEW's VRR on code-3 cells is close to circular on HEEW: those are the cells
  its own rule replaced in the published data, so a high C-HEEW VRR on code 3 restates how the code-3 set was built.
  The informative comparisons are C-HEEW against C-BDG2 on HEEW, and both cleaners on BDG2 (NB6).
- **Found before the test run (dry run, development seeds 100–104 on 2014–2022, PV and H, no test seed):** with the
  2014–2022 injection years, Heat CN02 at 8 % stopped short of its target in 2 of 5 seeds (realised 6.25 % and 5.49 %;
  target 6,299 of 78,740 eligible cells). The frozen redraw limit (`inject_nested`, 10,000 redraws in total per
  group) is reached because Heat building gaps are long (up to 2,208 h) and CN02's eligible runs are short; in
  2014–2017 every target was reached (1,491–6,785 redraws). The settings are not changed: the masks keep what was
  drawn and the realised rate is reported (D32). In the test phase the target check reports the groups that stopped
  short (`targets_not_reached` in `test_summary.json`) instead of failing the run.
- **Guide changes (v1.8):** §11 (measurements: the fill-method split; the VRR note; settings frozen).
- **Code:** `src/cleaners.py` (`run_c_heew`, `heew_fill_method`, `HEEW_METHODS`), `tests/test_injection.py`
  (`HeewFillMethod`), `tools/make_nb3_injection.py` (`--phase dev|test`; §6 fill-method split; §8 Wilcoxon).
  The development notebook `notebooks/NB3_injection.ipynb` was executed from the generator at commit 8fd13cd and is
  not re-run; the test-seed notebook is `notebooks/NB3_test_seeds.ipynb`.

### D37 — NB3 test seeds 0–9 spent; no NB3 setting may change [method, evaluation, NB3]
- **Request or reason:** author's instruction (2026-12-06): run the NB3 test seeds 0–9 (injection years 2014–2022)
  once with the frozen settings 1–14 (D36), then record them as spent (D08).
- **Change:** the test seeds were run once on 2026-12-06 (`notebooks/NB3_test_seeds.ipynb`, generated by
  `tools/make_nb3_injection.py --phase test`; runtime 165 min; 2,045 checks true). From now on:
  - no NB3 setting (the 14 settings of D36, the gap model, the PV daytime table, the holiday targeting, the cleaners,
    the scales, the bins, the subsets, the statistics) may change;
  - `results/nb3_injection/test_*` are not regenerated. The generator refuses to run the test phase when
    `test_summary.json` exists;
  - any further NB3 analysis is a new, labelled post-hoc analysis that reads the saved test files and does not
    re-draw the masks.
- **Reported as run, not repaired:** Heat CN02 at 8 % stopped short of its target in 5 of 10 seeds (seeds 0, 1, 3, 4,
  9; realised 6.03–6.58 % of 78,740 eligible cells, target 8 %), the redraw limit found in the dry run (D36). The Heat
  8 % rate over all groups is 7.985 % ± 0.036 % (7.931–8.024 %).
- **Alternatives considered:** none; the run is the one D08 and D36 allow.
- **Evidence:** `results/nb3_injection/test_summary.json` (`checks`, `targets_not_reached`), `test_injection.csv`.
  Numbers in `docs/results_summary.md` (section "NB3 — test seeds 0–9") and F32.

<a id="d38"></a>
### D38 — NB4 design on the development fold (accepted with D40–D46) [method, evaluation, NB4, NB5]
- **Status: accepted (author, 2026-12-06)** with the changes of D40–D45; the implementation choices are in D46.
  - R5 is settled unchanged (D41). MSTL + AutoETS is dropped (D42).
  - The universe is set per fold and E^del is split (D43). Aggregates search on all their series (D44).
  - LightGBM uses seeds 0–2 and the deep models' timing check comes first (D45).
  - D40 supersedes items 8 (seed 0), 9 (headline statistic) and 10 (Chronos-Bolt).
- **Earlier status:** accepted with the author's changes of D40 once R5 is settled (2026-12-06).
  Originally **proposed.** The choices marked *fixed* are the author's (2026-12-06); the rest are proposals for
  review. Only the development fold (train 2014–2016, validate 2017) is used until the design is accepted; test
  folds 2018–2022 are not run (D08).
- **Fixed by the author (2026-12-06):**
  1. Scope: Tier A/B as in guide §8. Horizons: h = 1, and day-ahead issued at 23:00 for hours 00–23 of the next day
     with only the information available at 23:00.
  2. Each training version uses its own values for inputs and targets: V0 published; V1 and V2 with NaN targets
     masked; inputs per D06. Observed weather from the same version, used as a perfect forecast.
  3. Calendar features include US federal holidays (the NB3 list, `injection.holiday_hours`).
  4. 20 hyperparameter configurations per model, the same budget for every model, selected on that version's own
     2017 validation targets (what a user of that version could do). Selection metric: MASE.
  5. Seeds 0–4 for stochastic models.
  6. Chronos-Bolt only if it runs within the compute budget; otherwise recorded as deferred.
- **Proposed:**
  1. **Information at the issue hour.** The reading stamped τ is known at τ. h = 1: the forecast of hour t is issued
     at t − 1. Day-ahead: issued at 23:00 of day D (τ); leads L = 1…24 are hours 00:00…23:00 of day D + 1; no value
     after τ enters any feature (unit test `test_no_value_after_issue_hour`).
  2. **Targets per version.** V0: every published cell that is not NaN and not −1 (−1 is HEEW's documented
     placeholder, as in E^all). V1, V3: PRESENT cells. V2: PRESENT cells only; the R6 fills (status S) are inputs,
     never targets (guide §7: targets are never filled). The same rule defines each version's validation targets.
  3. **Features** (LightGBM; Ridge uses the same lags plus its Tao-style terms): y at τ, τ − 1, τ − 2, τ − 3; y at
     t − 24, t − 48, t − 168, t − 336 (all ≤ τ since L ≤ 24); the means of y over the 24 h and 168 h ending at τ
     (NaN-aware); the version's weather at t (7 columns: temperature, dew point, humidity, wind speed, wind gust,
     pressure, precipitation); hour, weekday, month, holiday at t; the lead L (day-ahead); the series index
     (categorical). y and the target are divided by the series' **own-version scale** (mean |y_t − y_{t−168}| over the
     version's target pairs in the training years), so one model serves series of different size and the scale
     never uses provenance information. h = 1 is the day-ahead feature set with L = 1 and τ = t − 1.
  4. **Global vs per-series.** LightGBM, N-HiTS and PatchTST: one global model per variable × level (buildings;
     aggregates). Ridge, MSTL + AutoETS and the seasonal naives: per series. A series enters a version when it has a
     target and an own scale in the training years; every comparison is on the series in all compared versions
     (counts reported; Electricity buildings on the development fold: 139 of 147; 7 start in 2017–2019 and 1 is never
     installed).
  5. **Aggregates** (Total, CN01–CN04 where Tier A/B lists them) are modelled directly as their own series from the
     version's aggregate values: V0 published aggregates; V1 and V3 aggregates under the D20 fold rule; V2 R7
     aggregates; region Electricity and PV: V0 vs V2 (D26). Scored on Magg (E^meas), published (E^all) and the
     E^rep aggregate hours (D30). Bottom-up sums of building forecasts only as a later sensitivity check.
  6. **Day-ahead strategy.** LightGBM and Ridge: one direct model with the lead as a feature (24 rows per series
     and issue day). N-HiTS and PatchTST: a 24-step output from 23:00. MSTL + AutoETS: a 24-step forecast from
     23:00. Seasonal naive: y at t − 24 (daily) or t − 168 (weekly).
  7. **Hyperparameter spaces (20 configurations each; the same list for every version; drawn once with a fixed
     seed):**
     - LightGBM: configuration 0 = reference (learning rate 0.05, 63 leaves, min_data_in_leaf 100, feature and
       bagging fractions 0.8, lambda_l2 0.1, L2 loss); 1–19 drawn (NumPy seed 38): learning rate log-uniform
       [0.02, 0.2]; num_leaves {31, 63, 127, 255}; min_data_in_leaf {20, 50, 100, 200, 500}; feature_fraction and
       bagging_fraction U[0.5, 1]; lambda_l2 log-uniform [1e-3, 10]; objective {L2, L1}. Up to 3,000 rounds, early
       stopping after 100 rounds on the version's own 2017 targets (validation L1). Test folds (after acceptance):
       refit on 2014 to Y − 1 with the selected configuration and the development fold's best iteration count (no
       early stopping on test data).
     - Ridge (Tao-style vanilla): per series; features = trend, month, hour × weekday, temperature polynomial
       (T, T², T³) × month and × hour, plus the lag features of item 3; 20 values of alpha, log-spaced 1e-3 … 1e3.
     - MSTL + AutoETS (`statsforecast`, not yet installed): seasonal periods {(24, 168), (24, 168, 8766)} × training
       window {4, 8, 13, 26, 52} weeks × damped trend {allowed, not allowed} = 20.
     - N-HiTS, PatchTST (`neuralforecast`, not yet installed; run on Colab GPU): 20 random configurations from the
       library's Auto spaces restricted to input size {168, 336, 504} and learning rate log-uniform [1e-4, 1e-2];
       a fixed maximum of steps with early stopping on the version's own 2017 targets; seasonal-naive-filled inputs
       with a mask channel and a loss masked to the version's targets (D06).
     - Seasonal naive daily and weekly: no hyperparameters.
  8. **Selection metric.** Series-mean MASE on the version's own 2017 targets with the version's own scale (the
     guide's MASE scale needs M, which a user of V0 does not have). Seed 0 for the search; the selected
     configuration is refitted with seeds 1–4 (LightGBM: bagging and feature-fraction seeds).
  9. **Scores** (every version; guide Eq. 7): MASE with the guide's scale (M = 1 pairs in the training years; the
     same for every version; series without it not scored) on E^all (published truth), E^meas, E^rep and E^del (raw
     truth, D34), as the series mean, the median over series and the cell-pooled scaled MAE (E^rep and E^del are
     sparse: the pooled value is the primary one there); PV daytime nMAE (D35); mean ± s.d. over seeds 0–4.
  10. **Chronos-Bolt.** Not installed (PyTorch 2.2.0, CPU only, on this machine). Proposed budget: ≤ 4 h CPU for
      the development fold, Tier A, both horizons; otherwise deferred. Status: deferred until a timing check.
  11. **Controls after the main grid:** V3 as a fourth training version for LightGBM; the input-only contamination
      control of §7 (train on V1, predict with V0 inputs) for LightGBM.
- **Smoke test (2026-12-06):** LightGBM, Electricity buildings, h = 1, V0 and V1, development fold, with the full
  protocol (20 configurations, seeds 0–4): 23,525 s (6.5 h) on 8 threads, 6 checks true, no test year touched.
  Numbers in `docs/results_summary.md` (NB4 smoke test); diagnostics `tools/nb4_smoke_diag.py`; F33.
- **Open points for the author's review (from the smoke test):**
  1. **The 3,000-round cap binds.** 17 of 20 configurations (V0) and 16 of 20 (V1) did not stop before round 2,900,
     and 6 (V0) and 5 (V1) of the 9 configurations with a learning rate ≥ 0.08 also reached it; the selected
     configuration 9 (learning rate 0.034, L1, 127 leaves) ran 2,999–3,000 rounds in every seed. The cap is the same
     for every version, so the version comparison stays like for like, but no model is trained to convergence.
     Options: (a) keep 3,000 rounds as part of the equal budget and report the best iteration; (b) raise the cap
     (cost grows about linearly with rounds). Narrowing the learning rate would not make early stopping act (see the
     count above). Proposal: (a).
  2. **Compute.** Per version (Electricity buildings, h = 1): search 6,562–6,818 s, four refits about 1,940 s, and
     about 3,130 s of 2017 prediction and scoring outside the per-fit timer: about 3.3 h. Projection (not
     measured; linear in training rows): Tier A/B buildings are about 2.4 times as many series (146 + 91 + 45 + 46
     against 139), so V0–V2 × two horizons ≈ 46 h for the LightGBM development fold alone, before aggregates and
     test folds. Proposal: run NB4 as the resumable Colab loop the guide plans (§18, row "Compute").
  3. **One building dominates V1's series-mean MASE** (F33). The pre-specified statistic stays; proposal: report
     the median over series and the leave-one-building-out range next to the series mean in NB4 and NB5.
  4. **E^del is empty on the development fold** for Electricity buildings (one code-4 cell in 2017, in a building
     without a scoring scale). E^del is scored on the test folds only; counts per test year will be reported.
  5. **2017 scores are not out-of-sample:** early stopping and selection use each version's own 2017 targets. They
     check the pipeline; they are not results for H1–H3.
- **Guide changes:** none until accepted.
- **Code:** `src/forecast.py` (`version_series`, `version_weather`, `calendar`, `weekly_scale`, `samples`, `design`,
  `feature_names`, `lgbm_configs`, `mase_table`), `tests/test_forecast.py` (10 tests), `tools/make_nb4_forecast.py`
  (`--stage smoke`), `notebooks/NB4_smoke.ipynb`, `results/nb4_forecast/`.

### D39 — NB3 test seeds: post-hoc reporting (Holm, counterfactual decomposition, real random-draw share) [evaluation, NB3]
- **Request or reason:** author's instruction (2026-12-06): three post-hoc additions to F32, labelled "post-hoc
  reporting". They change no NB3 setting and re-draw no mask (D37 stands).
- **Change:**
  1. **Holm.** Every test-seed Wilcoxon gets a Holm-adjusted p-value within its family. A family is one comparison
     (C-HEEW vs C-snaive, C-HEEW vs C-lin) × one rate × one result (A or B), across variables, length bins (including
     the pooled bin) and cell subsets. Our reading: the FE-mean and FE-median tests are separate families, and tests
     with p = NaN (all differences 0) are not counted. Raw and adjusted p are reported side by side. A claim of a
     difference in F32 needs Holm p < 0.05.
  2. **Counterfactual decomposition.** C-HEEW* is C-HEEW with its random-draw cells replaced by C-snaive's values on
     the same cells, everything else unchanged. C-HEEW** replaces the ±24/168/720 h interpolated cells instead (Heat),
     and C-HEEW*** replaces both. FE is a cell-pooled mean and the method groups split a bin's result-B cells, so
     C-HEEW* follows exactly from the saved per-seed group means and cell counts (`test_fill_error_by_method.csv`).
     Share closed = (C-HEEW − C-HEEW*) / (C-HEEW − C-snaive), computed from the seed means.
  3. **Random-draw share, real vs injection.** Published HEEW codes 1–3 in building columns, with NB1's per-cell TCCA
     labels. A real gap is a contiguous run of codes 1–3 in one column, binned 1 / 2–3 / 4–24 / > 24 h. It is put next
     to the injection's share at 8 % (test seeds), with counts for the candidate explanations: gap length, removed
     neighbours (codes 2–3), θ = 0 columns, and series edges.
- **Alternatives considered:** one family across both statistics. It would double the family sizes and changes no
  conclusion: no FE-mean test reaches Holm p < 0.05 either way.
- **Evidence:** `results/nb3_injection/posthoc_*` (`tools/nb3_posthoc.py`, 14 checks true; Holm cross-checked against
  statsmodels 0.15.0 to 1e-16). Finding F32 (revised).
- **Code:** `tools/nb3_posthoc.py`.

### D40 — D38 accepted with the author's changes a–e; the NB4 grid waits for the R5 decision [method, evaluation, NB4, NB5]
- **Request or reason:** the author's review of the NB4 smoke test and D38 (2026-12-06).
- **Status:** D38 is accepted with the changes below **once R5 is settled**. The author chooses the R5 revision from
  F34; V2 and E^rep (code 3 minus R5, D30) are then rebuilt. V1 stays the pure raw arm, unchanged. The NB4 grid does
  not start before that.
- **Changes (author):**
  a. **Round cap.** The 3,000-round cap stays (equal budget). The best iteration of every fit is reported.
  b. **Search subset.** The hyperparameter search runs on a fixed 30 % random subset of the series in each
     variable × level (NumPy seed 38; the same subset for every version). The chosen configuration is then refitted
     on all series with seeds 0–4. The same rule applies to every model with a search.
     - Seed 0 is now a refit, not the search fit (D38 item 8).
     - Implementation: `forecast.search_subset` draws ceil(0.3 n) series without replacement and returns them
       sorted. `tools/nb4_search_subsets.py` writes `results/nb4_forecast/search_subsets.csv`.
     - Universe, which is raw-based and so the same for every version: buildings with ≥ 1 positive valid raw reading
       in 2014–2016, and the aggregates of guide §8. This gives Electricity 139 → 42, Cooling 96 → 29, Heat 63 → 19
       and PV 46 → 14 buildings; aggregates 5 → 2 (Electricity, Cooling), 2 → 1 (Heat) and 1 → 1 (PV).
     - Subset members outside a comparison's scope are dropped, not replaced, and counted.
  c. **Headline statistic.** At building level, the median over series. Also reported: the series mean and the
     leave-one-building-out range of the mean. For E^rep and E^del: the median over series plus the pooled scaled
     MAE. This replaces D38 item 9's "pooled is the primary value for sparse sets".
  d. **Colab loop.** NB4 runs as a resumable Colab loop over (variable, level, horizon, version, model, seed). It
     skips finished runs and records the versions and the backend in `summary.json`.
     - Compute estimate with change b: `tools/nb4_compute_estimate.py`, `results/nb4_forecast/compute_estimate.*`.
       Measured on this machine (8 threads) and projected linearly; numbers in `docs/results_summary.md`. For
       versions V0–V2 and both horizons, development fold / test folds:

       | Family | Development fold | Test folds |
       |---|---|---|
       | LightGBM | 24.2 h | 112.2 h |
       | Ridge | 0.3 h | 0.5 h |
       | MSTL + AutoETS as proposed | about 24,000 h (seasons (24, 168) only) | — |
       | Chronos-Bolt base | 255 h | 1,277 h |

     - N-HiTS and PatchTST are not timed (Colab GPU). Each needs 300 fits per model and Tier A variable on the
       development fold, and 300 on the test folds.
  e. **Chronos-Bolt: deferred.** The timing check covered Tier A, the development fold and day-ahead, on CPU (7 issue
     days, 1,638 contexts, `tools/chronos_timing.py`).
     - Base with a 2,048 h context takes 143.5 ms per context. That is 3.4 h for day-ahead and one version, but h = 1
       needs 24 times the contexts: 82 h per version, 255 h for both horizons and V0–V2.
     - The cheaper options also miss the budget: base with a 512 h context (28.4 ms) needs 50.6 h; small with a
       2,048 h context (30.0 ms) needs 53.3 h.
     - It does not fit D38's ≤ 4 h budget, so it is recorded as deferred.
     - Revisit on a GPU or as a day-ahead-only control. Day-ahead for V0–V2 with base and a 512 h context is 2.0 h
       for the development fold.
- **Open points for the author (from the estimate and F34):**
  1. **MSTL + AutoETS cannot run as proposed.** Each series and issue time needs its own decomposition:
     `forward()` costs as much as a fit, measured at 0.23–3.3 s for seasons (24, 168) and windows of 4–52 weeks. That
     is about 966 h for day-ahead alone on the development fold. D38's annual-season option (24, 168, 8,766) cannot
     work with windows of ≤ 52 weeks, which hold fewer than two annual periods; statsforecast runs it anyway, at
     1.1–107 s per fit. Proposal: drop it.
     A protocol choice is needed, for example:
     - MSTL + AutoETS day-ahead only, with the search on a fixed subsample of issue days; or
     - a cheaper classical model.
     A damped trend changed nothing on the timed series.
  2. **Cooling and Heat building counts.** Guide §8 lists 89–91 Cooling and 45 Heat buildings. The raw files have
     96 and 63 buildings with a positive reading in 2014–2016 (102 and 65 in 2014–2022). The definition behind the
     guide's counts needs fixing before the grid.
  3. **Aggregate subsets are tiny.** For aggregates the 30 % subset is 1–2 series, and 1 for Heat and PV. Confirm, or
     set a minimum.
  4. **Machine for LightGBM.** The LightGBM test folds take about 112 h on this machine; a Colab CPU (2 vCPU) would
     be slower (not measured). Choose where LightGBM runs.
- **Code:** `src/forecast.py::search_subset` (2 unit tests; 67 tests pass), `tools/nb4_search_subsets.py`,
  `tools/nb4_compute_estimate.py`, `tools/chronos_timing.py`. The last two need chronos-forecasting 1.5.3,
  transformers 4.49.0 and statsforecast 2.1.1 in a separate environment, because transformers 5 needs torch ≥ 2.6.

### D41 — R5 unchanged; gross-fault rules A and B rejected; BN139's code-3 readings undetermined; NB5 sensitivity without BN139 pre-stated [method, evaluation, NB2, NB4, NB5]
- **Request or reason:** the author's decision on F34 and D40 (2026-12-06).
- **Decision:**
  1. **R5 stays unchanged:** sentinels ≥ 1e7, and readings > 10 × the series' p99.9 (D21). V2 is not rebuilt.
     E^rep (code 3 minus R5, D30) is unchanged. V1 stays the raw arm.
  2. **Rule A (part > whole) is rejected.** It flags community-total dips and one-building PV communities, not
     building faults (F34):
     - Electricity: in 93.5 % of its 62 cells the total is below half its usual value.
     - PV: 5,223 of its 5,949 cells are in BN002, which is nearly CN01's whole PV total (median ratio 1.001).
  3. **Rule B (median + k·IQR) is rejected.** It flags BN139's code-3 readings (4,955 at k = 20, 4,417 at k = 50),
     whose status is undetermined. It also fails on columns whose positive readings have IQR = 0: Heat BN074 and
     BN147, 3,230 cells. That failure is added to F29 as a third instance of scale collapse.
  4. **BN139's code-3 readings: status undetermined.** The CN04 co-movement does not separate real load from a shared
     metering chain. F33 is updated: the V1 penalty on E^all at BN139 is an instance of evaluation contamination.
  5. **Pre-stated NB5 sensitivity check:** E^all, E^meas and E^rep are reported with and without BN139 (Electricity,
     building level). This is stated before any test-fold result.
- **Alternatives considered:** rule B with an IQR guard. Not pursued: it would still flag BN139, whose status is
  undetermined.
- **Guide changes (v1.9):** §15 (control (g): BN139 sensitivity).
- **Evidence:** F33 (revised), F34; `results/gross_faults/`.

### D42 — MSTL + AutoETS dropped; Ridge (Tao's vanilla benchmark) is the classical baseline [guide deviation, method, NB4]
- **Request or reason:** the author's decision on D40 open point 1 (2026-12-06).
- **Decision:**
  1. **MSTL + AutoETS is dropped** from NB4–NB6. The timing evidence (D40; `results/nb4_forecast/compute_estimate.json|csv`):
     - Each series and issue time needs its own decomposition, because `forward()` costs as much as a fit.
     - With seasons (24, 168), one fit + 24-step forecast took 0.23–3.3 s on BN002 Electricity (windows of 4–52
       weeks). Projected: about 966 h for day-ahead alone on the development fold, and 24,154 h for both horizons.
     - The annual-season option (24, 168, 8,766) was invalid: windows of ≤ 52 weeks hold fewer than two annual
       periods. statsforecast ran it anyway, at 1.1–107 s per fit.
  2. **Ridge regression on Tao's vanilla benchmark terms is the classical baseline** (playbook rule 8: classical +
     deep + the sub-field's standard tool). It is fitted per series. Its terms and search follow D38 item 7.
- **Alternatives considered:** MSTL + AutoETS day-ahead only, with the search on a subsample of issue days. Not
  taken: still about 966 h for one horizon, and h = 1 would have no classical model.
- **Guide changes (v1.9):** §8 (models table), §15 (baselines).
- **Evidence:** D40 (open point 1); `results_summary.md`, "NB4 — search subsets, compute estimate and Chronos-Bolt
  timing".

### D43 — Series universe per fold; the guide's building counts; E^del split into E^del-col and E^del-cell [guide deviation, evaluation, NB4, NB5]
- **Request or reason:** the author's decision on D40 open point 2 (2026-12-06).
- **Decision:**
  1. **Universe per fold:** the buildings with a positive valid raw reading (v = 1, > 0) in that fold's training
     years, plus the aggregates of guide §8. It is the same for every version.
     - A comparison uses the series present in all the compared versions. Present means at least one usable
       training target: in V0 a value other than −1; in V1–V3 status PRESENT. For aggregates, V1 and V3 also need
       the D20 fold rule (≥ 50 % of training hours present).
     - Counts are reported per fold and variable: `results/nb4_forecast/universe_counts.csv` (`tools/nb4_universe.py`).
  2. **The guide's earlier counts came from the published files,** where HEEW's EX columns are −1:
     - Cooling: 89 buildings with a positive published value, 91 with any value other than −1 (2014–2022).
     - Heat: 45 buildings with a positive published value. PV: 46. Electricity: 146.
     - The raw files have 102 Cooling and 65 Heat buildings with a positive valid reading (2014–2022); the 11
       Cooling and 25 Heat EX columns make the difference (`guide_count_check.csv`).
  3. **E^del is split:**
     - **E^del-col:** EX whole columns (D20). Scored for V1-, V2- and V3-trained models only; V0 has no such series.
     - **E^del-cell:** code-4 cells in columns that keep other readings. Scored for every version (D34).
- **Resolved by D47 (2026-12-06): option (a).** V1–V3 keep the valid raw readings of code 4 cells, so the EX columns
  are present in V1–V3. The text below is the state before D47.
- **Open point for the author (found when counting, 2026-12-06): E^del-col is empty in every version.**
  - V1, V2 and V3 set every code-4 cell to NaN (guide §7; D15), so an EX column is entirely NaN there. In V0 it is −1.
  - Every fold confirms it: the series present in V0, V1, V2 and V3 are the universe minus its EX members (Cooling
    11; Heat 19 on the development fold, 20 later). No version has a training target or an input for an EX series.
  - So no training version can forecast E^del-col; NB4 reports it as empty.
  - Options:
    - (a) V1–V3 keep the valid raw readings of the EX columns. This changes V1, V2 and V3; the author has said V1 stays
      unchanged.
    - (b) Drop E^del-col and keep E^del-cell.
  - E^del-col cells in the evaluation year: Cooling 96,173–96,624 (11 buildings); Heat 218,576–219,598 (25 buildings).
    Electricity and PV have no EX column.
- **E^del-cell in the universe** (`edel_split_counts.csv`):
  - 2017 (development fold): none. The 1 Electricity and 7 Cooling code-4 cells of 2017 are in buildings with no
    positive reading in 2014–2016.
  - 2018–2022, Electricity: 2–16 cells per year. Cooling: 511–1,652. Heat and PV: none.
- **Guide changes (v1.9):** §7 (evaluation-set table), §8 (scope and counts), §12 (effect of training on V0).
- **Amends:** D34 (E^del split; scoring rule per part).
- **Code:** `tools/nb4_universe.py`.

### D44 — Search subsets: buildings a fixed 30 % subset; aggregates every aggregate series [method, NB4]
- **Request or reason:** the author's decision on D40 open point 3 (2026-12-06).
- **Decision:**
  - Buildings: the fixed 30 % subset of D40 b, unchanged (NumPy seed 38; the same for every version).
  - Aggregates: the search runs on all aggregate series of the variable: Electricity and Cooling 5, Heat 2, PV 1.
  - As in D40 b, the subset is intersected with each comparison's scope at run time. On the development fold the
    building subsets hold 1 Cooling and 4 Heat EX buildings, which no version has. The effective subsets are
    therefore Electricity 42, Cooling 28, Heat 15 and PV 14 (D43).
- **Amends:** D40 b.
- **Code:** `tools/nb4_search_subsets.py` (rewrites `results/nb4_forecast/search_subsets.csv`; the building rows are
  unchanged).

### D45 — Seeds and machines; the deep-model timing check on a Colab GPU prepared [method, compute, NB4]
- **Request or reason:** the author's decision on D40 d and open point 4 (2026-12-06).
- **Decision:**
  1. **Seeds.** LightGBM refits use seeds 0–2; in the smoke test the seed s.d. was ≤ 0.001. N-HiTS and PatchTST
     keep seeds 0–4. Ridge and the seasonal naives are deterministic.
  2. **Machine.** The seasonal naives, Ridge and LightGBM run on this machine as one resumable loop
     (`tools/nb4_dev_run.py`, 8 threads). Finished units are skipped; LightGBM also resumes after each search
     configuration and each refit seed. Predictions go to `data/interim/nb4_dev/` (git-ignored) and one JSON per
     unit to `results/nb4_forecast/dev/runs/`.
  3. **Deep models.** No grid runs before a timing check on a Colab GPU:
     - Scope: one N-HiTS and one PatchTST configuration; Electricity buildings; development fold; both horizons; V0.
     - Each model × horizon is fitted twice, seed 0: on the search subset (42 buildings) and on all 139 in scope.
       The projection can then separate the per-fit cost from the per-series cost.
     - Budget: 1,000 steps, a validation check every 100 steps, early stopping off (the worst case).
     - The author runs the notebook. The projection for the full development-fold search and the test folds comes
       from `tools/nb4_deep_pull.py` after the outputs are pulled.
- **Implementation (prepared; run on a GPU 2026-12-07):**
  - `src/deep.py`: inputs, model construction, fit and 2017 prediction.
  - `tools/make_nb4_deep_timing.py` → `notebooks/NB4_deep_timing.ipynb`.
  - `tools/nb4_deep_bundle.py`: writes the input bundle (Electricity, V0, 2014–2017 only, 17.6 MB) and a SHA-256
    manifest. `--sync <Drive>` copies only the files whose hash differs. The notebook checks the hashes before it runs.
  - `tools/nb4_deep_pull.py`: checks the bundle hash and that a GPU was used, copies the JSONs to
    `results/nb4_forecast/deep_timing/` and the predictions to `data/interim/`, and writes the projection.
  - The notebook skips finished runs (resumable), records the backend, GPU and package versions in `summary.json`,
    and flushes Drive at the end.
- **Package pins:** neuralforecast 3.0.2 and ray 2.38.0.
  - neuralforecast 3.4.0 (the current release) needs pandas ≥ 2.3.3.
  - neuralforecast 3.0.2 works with this machine's pandas 2.2.0 and torch 2.2.0.
  - Newer ray versions need pyarrow ≥ 23 at import.
  - Locally they live in the separate environment (CLAUDE.md), with pyarrow pinned to 15.0.2.
  - neuralforecast 3.0.2 also pins torch ≤ 2.6.0. On Colab the notebook installs it with `--no-deps`, plus its
    dependencies (coreforecast, utilsforecast, pytorch-lightning, ray 2.38.0, optuna), so Colab's own torch stays;
    the torch version is recorded in `summary.json`.
  - **Implementation change (2026-12-07):** on Colab, ray is pinned to 2.45.0. Colab runs Python 3.13 and ray 2.38.0
    has no 3.13 wheel (research log, 2026-12-07). neuralforecast only imports ray; the runs do not use it. The local
    environment keeps 2.38.0. `summary.json` records the ray version.
  - **Implementation change (2026-12-07):** windows are built on demand (`deep._create_windows_lowmem`; methods.md,
    NB4 deep timing). On the T4, neuralforecast's own window code ran out of memory in the first N-HiTS h = 1 fit:
    it asked for 17.7 GiB. Fits and predictions are unchanged (equivalence test). The configuration (batch 32 series,
    1,024 windows) is unchanged.
- **Protocol points in the deep path, for the author's review:**
  - (a) **N-HiTS scaler "identity".** neuralforecast scales every exogenous column per window with the model's
    scaler. Binary or slow columns (holiday, filled, month) then have an IQR or s.d. near 0 inside a window and blow
    up. Local CPU check (6 buildings, day-ahead, 30 steps), 2017 E^meas MASE median: "robust" 10.25, "standard" 14.04,
    "identity" 0.91; "robust" without exogenous columns 0.65. y is already divided by its own-version scale
    (D38 item 3) and the weather is z-scored. Proposal: drop the scaler from N-HiTS's search space.
  - (b) **PatchTST is univariate.** neuralforecast's PatchTST takes no exogenous columns: no weather, no calendar
    and no mask channel (D06 asked for one). Its loss is still masked to the version's targets.
  - (c) **Windows.** h = 1 uses windows ending at every hour. Day-ahead uses 24-step outputs issued at 23:00:
    step 24, input sizes that are multiples of 24, and every series starting at 00:00.
  - (d) **Early stopping keeps the last weights.** neuralforecast does not restore the best checkpoint.
  - (e) **Fixed step budget.** The Auto spaces' max_steps (N-HiTS 500–1,500; PatchTST {500, 1,000, 5,000}) is
    replaced by a fixed budget (D38 item 7). The timing check uses 1,000.
- **Local code check (CPU; 6 buildings, 4 steps):** all 8 runs completed with finite predictions. Not a timing and not
  a score.
- **Timing check run (2026-12-07):** the author ran the notebook on a Colab T4; all 8 runs finished. Projection: 48.32
  GPU-hours for the development fold and 36.44 for the test folds (F37; results_summary). Whether and how the deep
  models run in NB4 is the author's decision (F37 open points).
- **Amends:** D38 items 7 and 8 (seeds), D40 d (where the loop runs).

### D46 — NB4 development fold: implementation choices for the seasonal naives, Ridge and the scores [method, evaluation, NB4]
- **Request or reason:** the author's request to run the development fold (2026-12-06). These choices were not fixed
  by D38 or D40–D45. They are the agent's, for the author's review; no test year is touched.
- **Seasonal naive:**
  - The forecast is the version's input value at t − 24 (daily) or t − 168 (weekly).
  - If that value is missing, the nearest earlier period is used: up to 7 days back (daily) or 4 weeks back
    (weekly).
  - If none of those has a value, the series' own-version training mean is used. Each version's fallback cells are
    counted.
  - Every source hour is ≤ t − 24, so the daily naive is the same forecast at h = 1 and day-ahead.
- **Ridge, per series:**
  - Columns: Tao's terms (292: trend; month; hour × weekday; T, T², T³; their month and hour interactions); the 10
    lag features of D38 item 3; 10 missing-share features for those lags; the lead as 24 indicators (day-ahead only).
  - T is the version's temperature, with gaps interpolated, z-scored on 2014–2016.
  - Lag inputs are seasonal-naive-filled (D06). Targets are only the version's target cells, scaled by its own
    scale.
  - Columns are standardised on the training rows; the intercept is not penalised.
  - The 20 alphas of D38 are solved from one SVD per series. A selection at either end of the grid is flagged.
- **Scores (guide Eq. 7):**
  - A series is scored only with the guide's scale (M = 1 pairs, 2014–2016). On the development fold, 2 of the 85
    Cooling buildings in scope have none, so 83 are scored.
  - Aggregate truth for E^meas and E^rep is the sum of the non-EX members' valid raw values (as for E^rep in D30).
  - PV: nMAE over daytime cells (D35), divided by the series' 99th percentile of M = 1 (aggregates: Magg = 1) truth in
    2014–2016.
  - Two scopes:
    - "V0V1V2": the series present in all three versions.
    - "V0V2" (aggregates only): the D26 comparison where V1 lacks an aggregate under the D20 fold rule.
  - Each metric is reported as the median over series (headline), the series mean, the leave-one-series-out range of
    the mean, and the pooled scaled error. The 2017 scores are the selection year, not out-of-sample.
- **Code:** `src/forecast.py` (`seasonal_naive`, `tao_terms`, `ridge_path`, `loo_range`; 5 new unit tests),
  `tools/nb4_dev_run.py`, `tools/nb4_dev_report.py`.

### D47 — V1–V3 keep the valid raw readings of code 4 cells; E^del-col is scored; reruns by input hash [guide deviation] [method, evaluation, NB2, NB4, NB5]
- **Request or reason:** the author's decision on the D43 open point (2026-12-06): option (a).
  - Code 4 cells are valid raw readings (F14), like code 3 cells, which V1 already keeps. Masking code 4 made the raw
    arm inherit HEEW's deletions.
  - The "code 4 history → NaN" rule of guide §7 (V1) is withdrawn.
- **Change:**
  a. **V1:** raw values. NaN only for invalid raw (v = 0) and for Z (Electricity and PV). Building cells at G, B and
     C hours keep their value (flagged), as before.
  b. **V2:** V1 + R1–R8 as before. R5 and R6 now also see the code 4 readings: R5 can remove a code 4 cell, and R6
     can fill a short gap next to one. R5's threshold was already computed on every positive valid raw reading, code
     4 included, so `r5_outlier` does not change.
  c. **V3:** C-BDG2 on V1, as before. S-H-ESD already ran on every valid raw value, so its removals do not change.
  d. **Aggregates:** EX members stay excluded in every version (D20), so V0–V3 aggregates measure the same quantity.
     A code 4 cell with its value now counts as present in the membership check. The D20 50 % rule table is
     recomputed per fold (`v1_aggregate_folds.csv`, `v3_aggregate_folds.csv`).
  e. **Evaluation:** the truth set M is unchanged (code 4 is not M = 1). E^del-col and E^del-cell are scored against
     raw values:
     - E^del-col: V1-, V2- and V3-trained models. For V0 the result is "no series, not forecastable", reported with
       the cell and building counts (a coverage result).
     - E^del-cell: every version.
     - *Scale (the agent's choice, for review):* an EX column has no M = 1 cell, so the guide's MASE scale and the PV
       p99 are undefined there. For EX columns they use the column's valid raw readings in the training years, with
       the same formula. Every other series keeps the guide's scale.
     - Scope: the E^del-col scores use the series present in V1 and V2 (scope "V1V2"). The V0–V1–V2 comparisons
       ("V0V1V2") do not contain EX buildings.
  f. **Search:** V1 and V2 units now also hold the EX buildings of the universe. The search subset is still the D40 b
     subset, drawn from the raw universe, which always contained the EX buildings, and intersected with each
     version's series. So the V1 and V2 searches can include EX buildings that the V0 search cannot.
  g. **Reruns (implementation):** each development-loop unit carries a hash of its input arrays (series and search
     names, values, target mask, weather and own scale, cut at 2017-12-31 23:00). Units finished before D47 were
     stamped with the hash from the version files they ran on (built 2026-12-05) before the rebuild. After the
     rebuild, only units whose hash changed are rerun. LightGBM progress made on other inputs is set aside, not
     reused.
- **NB3 is unaffected (a check, not an assumption):** NB3 read the raw values, the flags and V2's `r5_outlier`, never
  V1. The content hashes of `flags/*.npz` and of `r5_outlier` are compared before and after the rebuild
  (results_summary).
- **Guide changes (v1.10):** §5 (EX), §7 (V1 and V2 rows; E^del-col row), §8 (series per fold), §12 (effect of
  training on V0).
- **Amends:** D20 (item 1: code 4 cells no longer stay NaN; item 2: EX readings are kept in V1–V3 at building
  level), D34 (E^del-col scoring), D43 (open point resolved by option a).
- **Code:** `src/versions.py::build_variable`; `tools/make_nb2_versions.py` (D47 checks; `code4_cells.csv`);
  `tools/nb4_universe.py`; `tools/nb4_dev_run.py` (`input_hash`, `--stamp-input-hashes`); `tools/nb4_dev_report.py`.
- **Amended by D48 (2026-12-06):** item e: the EX-column scale is accepted, with a guard for a zero scale; E^del-col is
  reported as coverage first and scored only on cells with a positive raw reading.
<a id="d48"></a>
### D48 — Zero-scale guard; E^del-col as coverage first, accuracy on positive raw cells; truth > 0 rows for Heat and Cooling [guide deviation] [evaluation, NB4, NB5]
- **Request or reason:** the author's decisions on D47 e and F35 (2026-12-06), stated before the development-fold
  report.
- **Change:**
  a. **Scale (D47 e accepted, with a guard).** An EX column's MASE scale is mean |r_t − r_{t−168}| over its valid raw
     pairs in the training years. A series whose scale is 0 (every training pair equal) is left out of MASE and
     counted, per fold and variable. The same rule holds for every series, EX or not; a series without a pair is
     left out and counted too. A unit that leaves a series out because its own-version training scale is 0
     (`tools/nb4_dev_run.py`, unchanged since D46) is listed with it.
  b. **E^del-col: coverage first, accuracy second.**
     - *Primary (coverage):* per evaluation year and variable, the buildings and cells in E^del-col. For V0: "no
       series, not forecastable". This is the headline E^del-col result.
     - *Secondary (accuracy):* E^del-col is scored only on cells with a positive raw reading (raw > 0), for V1-, V2-
       and V3-trained models, with the cell count next to every score. Where there is no such cell (Cooling in every
       evaluation year, F35), the row reads "no positive cells" instead of a score. No E^del-col score is reported on
       all cells.
     - F35 gains the year range of the positive raw readings of every EX column.
  c. **Zero-heavy series in every evaluation set.**
     - Heat and Cooling: E^meas, E^all and E^rep MASE are also reported on the cells with truth > 0, as a secondary
       row next to all cells.
     - The headline stays as defined: MASE, median over series, all cells of the set.
     - PV (amended by the author, 2026-12-06): the headline row stays the daytime nMAE (D35). MASE on all cells
       (night included) is PV's secondary row, labelled "includes night zeros". The first version of D48 read it the
       other way round (the agent's reading); only the labels changed (`row_specs` in `tools/nb4_dev_report.py`:
       subset `all, includes night zeros`).
  d. **Applied in the development-fold report** (`tools/nb4_dev_report.py`); the loop continues unchanged, and stops
     before the test folds.
- **Implementation:**
  - `src/forecast.py::weekly_scale_parts`, `scale_status` (`ok`, `zero`, `no_pairs`); `weekly_scale` is unchanged in
    value (NaN for zero or no pair). Unit test `test_scale_status_zero_and_no_pairs`.
  - `tools/nb4_universe.py`: per fold × variable × level, the evaluation scale of every universe series from the
    fold's training years only (`eval_scale_zero`, `eval_scale_no_pairs` in `universe_counts.csv`; the series in
    `eval_scale_status.csv`); the positive E^del-col cells and buildings per evaluation year (`edel_split_counts.csv`);
    the positive-reading years of every EX column (`ex_column_positive_years.csv`). Counts only; no model is fitted
    or scored on a test year.
  - `tools/nb4_dev_report.py`: rows by (set, subset, metric, role, status); `coverage_E_del_col.csv` (replaces
    `coverage_V0_E_del_col.csv`, never committed); `series_left_out.csv`.
- **Evidence (counts):** `results/nb4_forecast/eval_scale_status.csv`: Cooling BN055 and BN105 (not EX) have an
  evaluation scale of 0 in every fold; no EX column of any fold's universe has a zero scale. E^del-col cells with a
  positive raw reading: Cooling 0 in every evaluation year; Heat 7,198–21,683 (results_summary, D48).
- **Guide changes (v1.11):** Eq. 7 (zero-scale guard; PV rows), §7 (E^del-col row), §12 (effect of training on V0;
  point accuracy).
- **Amends:** D34 (E^del-col scoring), D35 (PV gains a secondary row, MASE on all cells; the daytime nMAE stays the
  headline), D47 (item e).
- **Code:** `src/forecast.py`; `tools/nb4_universe.py`; `tools/nb4_dev_report.py`; `tests/test_forecast.py`.

### D49 — Deep models in NB4: N-HiTS both horizons, PatchTST day-ahead only; aggregates reuse the building configuration; a fixed 1,000-step budget; re-projection [guide deviation] [method, compute, NB4]
- **Request or reason:** the author's decisions on F37 (2026-12-07).
- **Decision:**
  1. **Scope of the deep models.**
     - N-HiTS: Tier A (Electricity and Cooling; buildings and aggregates), h = 1 and day-ahead, versions V0–V2,
       20 configurations, seeds 0–4.
     - PatchTST: the same, day-ahead only; no PatchTST at h = 1. Reason: compute (PatchTST h = 1 was 38.7 of the 85
       projected GPU-hours, F37), and transformers are mainly used for multi-step forecasting.
  2. **Deep aggregates reuse the building-level configuration.** For N-HiTS and PatchTST the hyperparameter search
     runs at building level only, on the fixed 30 % subset (D40 b, D44). The configuration chosen per (model,
     variable, horizon, version) is refitted on that variable's aggregates with seeds 0–4; there is no aggregate
     search. LightGBM and Ridge keep their own aggregate search (D44). The asymmetry is a limitation (guide §18).
  3. **Step budget.** Every deep fit keeps the 1,000-step cap, the same in every version. Per fit, the step with the
     lowest validation loss and the validation-loss slope over the last 100 steps are recorded
     (`deep.budget_stats`); the reports give how many fits were still improving (slope < 0), and deep-model results
     carry the label "budget-capped" in results_summary.
  4. **Projection and run plan.** Re-project the GPU hours with items 1–3, development fold and test folds separately,
     per model and horizon. If the total is ≤ 35 GPU-hours, prepare the Colab resumable loop for the development fold
     (sync by hash, skip finished units, strip Colab's user metadata on pull, pull the outputs after each session).
     If it is above 35, stop and report it with the effect of cutting both deep models to 10 configurations. The deep
     development-fold report joins the LightGBM/Ridge report (same tables and headline rules). No test folds.
- **Outcome of item 4 (2026-12-07; `tools/nb4_deep_projection.py`, `results/nb4_forecast/deep_timing/`
  `projection_d49.json`):** 37.51 GPU-hours (development fold 16.13, test folds 21.38) > 35. **Stopped: the Colab
  loop is not prepared.** With 10 configurations for both deep models: 32.37 GPU-hours (development 10.99, test folds
  21.38 unchanged). "Total" is read as development + test folds, as in F37's 85 GPU-hours; the development fold alone
  is 16.13. Waiting for the author.
- **Budget statistics of the 8 timing fits (item 3, `timing_budget.csv`):** the validation loss fell over the last
  100 steps in 7 of 8; the lowest loss was at the last check (1,000) in 6 of 8.
- **Amended by the author (2026-12-08):** both deep models keep 20 configurations (the same budget as every other
  model). The 37.51 GPU-hour total (development 16.13, test folds 21.38) is accepted; the 35 GPU-hour threshold of
  item 4 was a rough limit, not a design rule. The Colab loop for the development fold is prepared (D50).
- **Guide changes (v1.12):** §8 (models table, deep-model scope, search and budget), §15 (deep models), §18 (two
  limitation rows; compute row).
- **Amends:** D44 (the deep models' aggregates have no search), D45 (scope of the deep models; protocol point e: the
  budget is 1,000 steps for every deep fit).
- **Code:** `src/deep.py::budget_stats` (tests in `tests/test_deep_lowmem.py::BudgetStats`, numpy only);
  `tools/nb4_deep_projection.py`.

### D50 — NB4 deep models on the development fold: the Colab resumable loop; every fit runs 1,000 steps and predicts with the best validation check's weights [method, compute, NB4]
- **Request or reason:** the author's request to prepare the Colab loop for the deep-model development fold (D49
  scope, amended; 2026-12-08), and the author's answer on stopping (2026-12-08).
- **Decision (author):** every N-HiTS and PatchTST fit runs the full 1,000 steps, with no early stopping, and checks
  the validation loss on the version's own 2017 targets every 100 steps. Before the 2017 prediction, the weights of
  the check with the lowest validation loss are restored. This is the counterpart of LightGBM predicting with its best
  round. neuralforecast's own early stopping would keep the last weights (D45 d).
- **Implementation choices (the agent's, for review; no test year is touched):**
  a. **Configurations** (`deep.dev_configs`): configuration 0 = the timing check's (`deep.TIMING_CONFIGS`);
     configurations 1–19 drawn once (NumPy `default_rng(38)`, per model) from neuralforecast 3.0.2's AutoNHITS and
     AutoPatchTST spaces, restricted as D38 item 7 says (input size {168, 336, 504}, learning rate log-uniform
     [1e-4, 1e-2]) and D49 (1,000 steps). N-HiTS: scaler "identity" (D45 a); pooling, downsampling, batch size
     (series) and windows batch from the Auto space. PatchTST: hidden size, heads, patch length, scaler
     ({identity, robust, standard}; no exogenous column, so D45 a does not apply), RevIN, batch sizes from the Auto
     space; stride 8 (library default; not in the Auto space). One list for every variable, level, horizon and version
     (as LightGBM's).
  b. **Selection:** the series-mean MASE on the version's own 2017 targets with the own-version scale (D38 item 8;
     the formula of `tools/nb4_dev_run.py::own_val_mase`), from the 2017 prediction of the restored weights; ties go
     to the lowest index; a configuration without a finite score is not eligible.
  c. **Fits:** search on the fixed building subset with seed 0; refits of the selected configuration with seeds 0–4
     on all buildings; the aggregates get seeds 0–4 of the same configuration (D49 item 2).
  d. **Inputs:** one bundle file per variable × level × version, built with the rules of `tools/nb4_dev_run.py`
     (`unit_data`). In all 12 files the input hash equals the one recorded by the 6 CPU units (naive, Ridge,
     LightGBM × 2 horizons) of the same variable, level and version, so the deep models see the same series, values,
     targets, weather and scales. The bundle ends at 2017-12-31 23:00.
  e. **Units and resuming:** one unit = (model, variable, level, horizon, version, configuration or seed); 18 groups
     × (20 + 5 + 5) = 540 units. A unit is skipped when its JSON exists with the same settings and the same
     bundle-file hash (and its prediction, for a refit). Files are written to a temporary name and renamed. A session
     starts no unit after `STOP_AFTER_H` hours (default 5.5), then writes `summary.json` and flushes Drive.
  f. **Recorded per fit (D49 item 3):** the restored step and loss; `deep.budget_stats` (best step, the slope of the
     validation loss over the last 100 steps, "improving" = slope < 0; Lightning's step-0 sanity check skipped);
     fit, prediction and frame times; the own-target MASE. Predictions (2017, kW) are saved for refits only.
  g. **Pull:** `tools/nb4_deep_dev_pull.py` checks every unit's bundle hash, the GPU and that no test year was used;
     drops Colab's user metadata from the notebook; writes `status.csv` and `status.json`.
- **Checks (2026-12-08):**
  - `tests/test_deep_dev.py` (neuralforecast environment, CPU): the 20 configurations per model are fixed and in the
    space; every configuration fits (N-HiTS at both horizons, PatchTST day-ahead; 2 steps); with the callback the
    training and validation trajectories are unchanged, the restored step is the best check (step-0 sanity check
    excluded), and predictions equal the last-weights fit when the best check is the last (N-HiTS case) and differ
    when it is not (PatchTST case, best at step 2). 11 tests OK there; main suite 77 OK (7 skipped).
  - Smoke run of the notebook as a script (CPU; 2 groups, 6 series, 2 configurations, 2 seeds, 4 steps): 12 units;
    a second run skipped all 12; with `STOP_AFTER_H = 0` no unit started; a removed unit was rerun with the same
    score. `nb4_deep_dev_pull.py --smoke` read them back.
- **Guide changes (v1.13):** §8 ("Deep models": the best check's weights are restored).
- **Amends:** D38 item 7 (no early stopping for the deep models; the best check's weights instead), D45 d.
- **Code:** `src/deep.py` (`DEV_SPACE`, `dev_configs`, `best_weights_callback`, `make_model(keep_best=True)`,
  `fit_predict` returns the restored step, `budget_stats` skips step 0, `clean_colab_notebook`);
  `tools/nb4_deep_dev_bundle.py`; `tools/make_nb4_deep_dev.py` → `notebooks/NB4_deep_dev.ipynb`;
  `tools/nb4_deep_dev_pull.py`; `tests/test_deep_dev.py`; `tools/nb4_deep_pull.py` uses `clean_colab_notebook`.
- **Outcome (2026-12-12):** run by the author in 5 Colab sessions (2026-12-08 to 2026-12-12; the first two on the free
  tier, each ended by Colab's GPU usage limit, then Colab Pro): 540 of 540 units, 15.82 GPU-hours, all on a Tesla T4;
  every pull check passed. Pull additions: `--zip` and `--notebook` (Drive for desktop had not synced), pace against
  the projection, software per unit (Python 3.13.16 in session 1, 3.13.18 after; every other version the same). The
  deep units are joined into `tools/nb4_dev_report.py` (D49 item 4; F38).
- **Clarification (2026-12-12; the author's item 6 of the F36/F38 decisions, no change):** configuration 0 is in every
  model's search (deep models: `cfg00` in all 18 groups; LightGBM: `LGBM_REFERENCE`, configuration 0 of every unit).
  It is each model's reference configuration, not exactly the library default (checked against the installed
  libraries): N-HiTS configuration 0 = neuralforecast 3.0.2 defaults except `n_freq_downsample` [168, 24, 1]
  (default [4, 2, 1]) and input size 336 (no default); PatchTST configuration 0 = defaults except learning rate 1e-3
  (default 1e-4) and input size 336; LightGBM configuration 0 differs from lightgbm 4.6.0's defaults in 5 parameters
  (learning rate 0.05 vs 0.1, 63 vs 31 leaves, min_data_in_leaf 100 vs 20, feature and bagging fraction 0.8 vs 1.0,
  lambda_l2 0.1 vs 0); Ridge has no configuration 0 and neither grid contains scikit-learn's default α = 1 (D52).

### D51 — NB4 test design frozen: seasonal naives and LightGBM; their test folds 2018–2022 run once [method, evaluation, NB4, NB5]
- **Request or reason:** the author's decisions on F36 and F38, item 1 (2026-12-12): freeze LightGBM and the seasonal
  naives, run their test folds now (local, resumable), save every fitted model with its feature pipeline, then record
  the test folds as spent.
- **Frozen settings** (no setting below may change after the run):
  1. **Folds (D07, D08):** for Y = 2018, …, 2022: train on 2014 to Y − 1, evaluate on Y. Each runs once.
  2. **Series (D43):** the fold's universe (`results/nb4_forecast/universe_series.csv.gz`, fold = Y) present in the
     version (V0: a value other than −1; V1–V3: status PRESENT; V1 and V3 aggregates under the D20 fold rule), with a
     finite, positive own-version scale and at least one target in 2014 to Y − 1. Others are dropped and listed.
  3. **Inputs and targets per version (D38 item 2):** V0 published values (−1 → NaN; target = every non-NaN cell);
     V1 and V3 PRESENT cells; V2 PRESENT cells as targets, the R6 fills as inputs only. The version's weather at the
     target hour (a perfect forecast). Every array ends at the last hour of Y.
  4. **Horizons (D38 item 1):** h = 1 (issued at t − 1); day-ahead issued at 23:00 for hours 00–23 of the next day.
  5. **LightGBM features (D38 item 3):** y at τ, τ − 1, τ − 2, τ − 3; y at t − 24, t − 48, t − 168, t − 336; the means
     of y over the 24 and 168 hours ending at τ; the 7 weather columns at t; hour, weekday, month and US federal
     holiday at t; the lead (day-ahead); the series index (categorical). y and the target are divided by the series'
     own-version scale: mean |y_t − y_{t−168}| over the version's target pairs in 2014 to Y − 1.
  6. **LightGBM model:** lightgbm 4.6.0; one global model per variable × level × horizon × version; the configuration
     selected on the development fold for that unit (`results/nb4_forecast/dev/selected.csv`); per seed 0–2 (bagging
     and feature-fraction seeds, D45), the number of rounds is the development refit's best iteration for that seed
     (at most 3,000; D38 item 7, D40 a); no early stopping, no evaluation-year target in training. Parameters:
     max_bin 255, force_row_wise, deterministic, 8 threads, bagging_freq 1, feature_pre_filter off.
  7. **Seasonal naives (D46):** daily = the version's value at t − 24 (else t − 48 … t − 168), weekly = at t − 168
     (else t − 336 … t − 672), else the series' own-version mean over 2014 to Y − 1 (counted).
  8. **Versions:** the naives V0–V2; LightGBM V0–V2 and V3, the control of D38 item 11. V3 had no development unit:
     its development fold runs first with the V0–V2 protocol (20 configurations; buildings on the fixed 30 % subset,
     aggregates on all series; selection by the series-mean MASE on V3's own 2017 targets; refits with seeds 0–2 and
     early stopping on 2017; `tools/nb4_dev_run.py --versions V3`). Its test refits then follow item 6.
  9. **Scoring (after the run):** the evaluation sets and rows of D48 (headline MASE median over series, all cells;
     PV daytime nMAE; truth > 0 rows for Heat and Cooling; E^del-col coverage first, then accuracy on positive raw
     cells for V1–V3), the guide's scale from the fold's training years (`eval_scale_status.csv`, zero-scale guard),
     scopes V0V1V2 (aggregates also V0V2; E^del-col V1V2), with the series mean, the leave-one-series-out range and
     the pooled scaled error; LightGBM mean and s.d. over seeds 0–2. "Lowest" and "tie" follow D54.
  10. **Saved per unit and fold** (for D53, predictions with other inputs without refitting): the predictions
      (`data/interim/nb4_folds/pred/`), the LightGBM boosters (`data/interim/nb4_folds/models/*.txt.gz`, model text)
      and the feature pipeline in the run JSON (`results/nb4_forecast/folds/runs/`: series names in code order,
      own-version scales, feature names, categorical column, parameters, rounds, the naive fallback means, input hash,
      hashes of the tool and of `src/forecast.py`).
  11. **Gate:** every unit's development fold (train 2014–2016, predict 2017) runs first through the same code and
      must reproduce the saved development predictions exactly, for every seed; a difference stops the run before any
      test year. Checked before the launch on the 24 Heat and PV aggregate units (naives and LightGBM, 3 seeds): all
      exact.
- **Run:** started 2026-12-12 (`data/interim/nb4_folds/chain.sh`): (1) naives and LightGBM V0–V2, the development
  fold of every unit, then 2018, …, 2022; (2) LightGBM V3 development fold (search and refits); (3) LightGBM V3, the
  development-fold check, then 2018, …, 2022. Rough estimate from the development refit times (6.16 h) scaled by the
  training years (4–8 against 3): about 4 days on this machine; progress in the research log.
- **Interruption and relaunch (2026-12-12):** the chain ran as a background task of the agent session; a restart of
  that session killed it during the development fold (LightGBM Electricity buildings h = 1 V1, seed 2; seeds 0–1 of
  that unit saved; no test year touched). Relaunched at 11:12 local time, resuming at that seed, as a process of its own
  (`data/interim/nb4_folds/launch.ps1`, started through WMI; it also keeps the PC from sleeping while the chain runs);
  Python and the user's package paths are set explicitly in `chain.sh` (checked: numpy 1.26.4, pandas 2.2.0,
  lightgbm 4.6.0). The finished units are skipped by their settings and input hashes, as designed.
- **After the run:** record "test folds spent" for the seasonal naives and LightGBM here and in the guide.
- **Not frozen here:** Ridge (D52; frozen later by D57 and run in this chain), N-HiTS and PatchTST (no test fold).
- **Code:** `tools/nb4_fold_run.py`; `tools/nb4_dev_run.py --versions`.


### D52 — Ridge α grid widened to 20 values log-spaced from 1e-5 to 1e5; the Ridge development fold rerun [guide deviation, method, NB4]
- **Request or reason:** the author's decisions on F36 and F38, item 2 (2026-12-12). F36 (b): with the D38 item 7 grid
  (20 values, 1e-3 … 1e3) Ridge selected an edge of the grid in 20 of 48 development units.
- **Decision (author):** the grid becomes 20 values log-spaced from 1e-5 to 1e5 (`np.logspace(-5, 5, 20)`; the same
  budget of 20). The Ridge development fold is rerun; the report gives how many selections are still at an edge.
  Ridge's test folds wait for the author's review.
- **Implementation (the agent's):** `src/nb4_models.py` (`RIDGE_ALPHAS_D52`, `ridge_fit`, `ridge_predict`; the same
  SVD solution as `forecast.ridge_path`, checked equal with `np.array_equal` on random data). `tools/nb4_dev_run.py`
  uses it; the Ridge units carry `ridge_alphas = "D52: logspace(-5, 5, 20)"` in their settings, so only the 48 Ridge
  units rerun (dry run: 48 Ridge reruns, LightGBM and naive units kept). Every Ridge unit now also saves its fitted
  model for D53: per series the standardisation, the coefficients for all 20 α, the selected index, the temperature
  z-score and the own-version scale (`data/interim/nb4_dev/models/ridge_<k>_<level>_<h>_<V>.npz`, git-ignored).
  Neither grid contains α = 1 (scikit-learn's default): a 20-value grid symmetric about 10^0 skips it.
- **Amends:** D38 item 7 (the Ridge grid), D46 (Ridge).
- **Outcome:** see F39.

### D53 — Version effect = training effect + input effect; predictions with swapped inputs [guide deviation, method, evaluation, NB4]
- **Request or reason:** the author's decisions on F36 and F38, item 3 (2026-12-12). F36 (c): guide §12 calls the
  V0 vs V1/V2 difference the "effect of training", but a model trained on a version is also fed that version's inputs.
- **Decision (author), pre-stated before any test fold is scored:**
  1. Guide §12: the row "Effect of training on V0" is renamed "Version effect (training and inputs)".
  2. For a model M trained on version A and fed the inputs of version B, the score is S(A, B). For V1 (and V2)
     against V0: total effect = S(V1, V1) − S(V0, V0); training effect = S(V1, V0) − S(V0, V0) (same inputs); input
     effect = S(V0, V1) − S(V0, V0) (same model); interaction = total − training − input. The seasonal naives have an
     input effect only (to be checked).
  3. Prediction with swapped inputs (no refit) for LightGBM, Ridge and the seasonal naives: on the development fold
     now; on the test folds later, from the saved models (D51 item 10). N-HiTS and PatchTST: the same if the
     prediction-only GPU time of the development fold is ≤ 1 h; otherwise deferred.
  4. Report on the development fold: the decomposition for E^meas, E^all and E^rep (median over series), per
     model × variable × horizon, labelled "selection year".
  5. Guide §7: the input-only control (train on V1, feed V0 inputs) becomes part of this decomposition.
- **Implementation choices (the agent's, for review):**
  a. "Inputs of version B" = every input that comes from a version: B's load values (all lags and rolling means) and
     B's weather. Truth and evaluation sets are the guide's and do not depend on the version (D34).
  b. The model's pipeline stays A's: A's own-version scale divides B's load inputs and multiplies the prediction back,
     A's series index, A's temperature z-score (Ridge), A's fallback mean (naives). The swapped score therefore
     includes any scale difference between A and B; the alternative (B's own scale) would change A's pipeline.
  c. Series: those present in both A and B; the decomposition is reported on scope V0V1V2 (the series present in all
     three versions, as the development report), so the four scores of one effect use the same series.
  d. S(A, A) from the swap code must equal the saved prediction exactly (check before any swapped score).
  e. Seeds: LightGBM per seed 0–2, then the mean of the medians (as the report); Ridge and naives are deterministic.
  f. Deep models: the Colab loop saved predictions but no weights, so prediction-only is not possible; swapped inputs
     would need refits: 3.70 GPU-h for seeds 0–2 (building and aggregate refits; 6.15 GPU-h for seeds 0–4), more than
     the 1 h limit. **Deferred.**
- **Guide changes (v1.14):** §7 controls, §12 row renamed and the decomposition stated.
- **Outcome:** see F40.

### D54 — Rule for "lowest" and "tied" in a row, stated before the test folds [guide deviation, evaluation, NB4, NB5]
- **Request or reason:** the author's decisions on F36 and F38, item 4 (2026-12-12). F38: on the development fold
  Cooling h = 1 had a lowest median by a small margin.
- **Decision (author):** in a row (variable × level × horizon × set × version), model A is "lowest" only if its
  per-series MASE is lower than the next model's by a Wilcoxon signed-rank test across series, Holm-adjusted within
  the row family, p < 0.05. Otherwise the models are "tied". Aggregates (≤ 5 series): no test is possible; the ranking
  is reported with "not tested". Cooling h = 1 on the development fold is reported as a tie (F38).
- **Implementation choices (the agent's, for review):**
  a. "The next model" = the model with the second-lowest median in the row; the pair is compared on the series both
     have (per-series values; LightGBM and deep models: the mean over seeds).
  b. Two-sided test (scipy `wilcoxon`, zero differences dropped; the convention of D39), "lowest" also needs the
     median paired difference < 0.
  c. Row family = one table of one fold: the same level, scope, set, subset and metric, over every variable, horizon
     and version in it; Holm step-down (`nb4_scoring.holm`, as `tools/nb3_posthoc.py`).
  d. A row with ≤ 5 paired series is "not tested" (every aggregate row; 5 Electricity and Cooling aggregates, 2 Heat,
     1 PV).
  e. Headline rows (D48) only; PV's headline metric is daytime nMAE, so its test runs on nMAE.
- **Code:** `tools/nb4_dev_report.py` → `results/nb4_forecast/dev/lowest_test.csv`; the same code will score the test
  folds.
- **Outcome:** see F39 (development fold).

### D55 — Deep-model budget check on the development fold: N-HiTS at 3,000 steps [compute, control, NB4]
- **Request or reason:** the author's decisions on F36 and F38, item 5 (2026-12-12). A control, not a design change
  unless the author decides so: 374 of 540 deep fits were still improving at the last check of 1,000 steps (F38); of the 18 fits rerun here, 16 were (Cooling day-ahead 7 of 9, Electricity h = 1 9 of 9).
- **Decision (author):** N-HiTS, Cooling buildings, day-ahead, and N-HiTS, Electricity buildings, h = 1; V0, V1, V2;
  seeds 0–2; each group's selected configuration; 3,000 steps with the same validation checks. Report, for 1,000 vs
  3,000 steps: the medians on E^meas and E^all, the V1 − V0 and V2 − V0 gaps, the share of fits still improving at
  3,000 and GPU time. A Colab notebook with the same safeguards (T4 check, hash sync, metadata stripped,
  AUTO_SHUTDOWN); the author runs it.
- **Implementation (the agent's):**
  a. `tools/make_nb4_deep_budget.py` → `notebooks/NB4_deep_budget.ipynb`; the development loop's bundle and manifest
     on Drive (`heew-nb4-deep-dev/`, checked equal to the local manifest on 2026-12-12), outputs in `out_budget/`.
     The notebook stops unless the GPU is a Tesla T4 (the 1,000-step fits ran on a T4) and unless deep.py has the
     loop's hash; the selected configurations (Cooling day-ahead: 9 in V0–V2; Electricity h = 1: 16 in V0–V2) are
     embedded and checked against Drive's `_selected.json`; resumable; `AUTO_SHUTDOWN = True` releases the runtime
     (`google.colab.runtime.unassign()`) after the summary and the Drive flush.
  b. The 1,000-step arm is the loop's own refits of seeds 0–2 (same configuration, seeds, inputs, code, GPU type), so
     only the 18 3,000-step fits run.
  c. neuralforecast's N-HiTS halves its learning rate every max_steps // 3 steps (library default num_lr_decays = 3):
     at 3,000 steps after 1,000 and 2,000, at 1,000 after 333 and 666. This is the library's behaviour at a 3,000-step
     budget and is kept; the two arms therefore differ in schedule as well as in length.
  d. `tools/nb4_deep_budget_pull.py` pulls and checks (bundle hash, deep.py hash, T4, configuration, 3,000 steps, no
     test year), strips Colab's user metadata from the notebook, scores both arms on E^meas and E^all (scope V0V1V2,
     median per seed, mean over seeds 0–2), and checks that its 1,000-step medians equal the development report's
     (checked on 2026-12-12: equal to 1e-12 for all 36 rows).
- **Projection (before the run):** from the loop's fit times of the same 18 fits at 1,000 steps (0.94 GPU-h), fit time
  × 3 plus frame and prediction time: about 2.8 GPU-hours on a T4 (Cooling day-ahead 0.8 h, Electricity h = 1 2.0 h);
  one session.
- **Checks:** the notebook as a script on CPU (6 series, V0, seed 0, 4 steps): 2 fits; the pull tool read them back
  and scored them (`--smoke`).
- **Outcome (2026-12-12):** the author ran the notebook on a Colab T4; pulled from the downloaded zip and notebook
  (`--zip`, `--notebook`; Drive for desktop had not synced `out_budget/`). All checks passed (18 of 18 fits, T4,
  hashes, configurations; 1,000-step medians equal the development report's per-seed medians, ≤ 5.6e-17). Result F41:
  medians −4 to −10 %, Cooling day-ahead gaps −22 to −37 % (still positive), Electricity h = 1 gaps within ±0.006,
  N-HiTS below LightGBM for Electricity h = 1; 10 of 18 fits still improving at 3,000 steps; 2.82 GPU-h (× 2.99).
  The step count of the deep test folds is the author's decision; no deep test-fold notebook is prepared until then.

### D56 — Version effect: the symmetric decomposition is the headline; the deep models are decomposed on the test folds only [guide deviation, method, evaluation, NB4]
- **Request or reason:** the author's two decisions on F40 (2026-12-12).
- **Decision 1 (author):** the headline training and input effects are the averages of the two orders:
  training = ½·[S(V1, V0) − S(V0, V0)] + ½·[S(V1, V1) − S(V0, V1)];
  input = ½·[S(V0, V1) − S(V0, V0)] + ½·[S(V1, V1) − S(V1, V0)].
  They sum exactly to the total S(V1, V1) − S(V0, V0); the same for V2 against V0. Both one-order versions (training
  measured with V0 inputs and with V1 inputs; input measured on the V0 model and on the V1 model) and the interaction
  of F40 (total − training with V0 inputs − input on the V0 model) are reported as well. Applies to the
  development-fold tables (naives, Ridge, LightGBM when ready) and to the test folds. Guide §12 and F40 updated.
- **Decision 2 (author):** no development-fold refit of N-HiTS and PatchTST (3.7 GPU-h not justified); their
  decomposition is deferred to the test folds. The deep test-fold notebook (not built, not run) must save per unit the
  final weights (the weights it predicts with) and the input pipeline, so predictions with swapped inputs can be made
  after the run.
- **Implementation (the agent's):** `tools/nb4_version_effect.py`: `decomposition.csv` columns `training`, `input`
  (headline, D56), `training_V0_inputs`, `training_B_inputs`, `input_V0_model`, `input_B_model`, `interaction`,
  `sum_check` (= training + input − total; the tool stops if any |sum_check| ≥ 1e-12). Each symmetric part equals its
  one-order version measured on V0 plus half the interaction. Outputs are merged per unit, so LightGBM is added when its
  boosters exist; `--decompose-only` recomputes from `scores.csv`.
- **Storage estimate for the deep test-fold notebook (for the Colab plan):** per unit the `state_dict` of the selected
  configuration in float32 (`torch.save`, measured on the development selections): N-HiTS 14.7–19.2 MB (3.68–4.79 M
  parameters), PatchTST 2.2 MB (0.53 M parameters). Test-fold plan of the D49 projection: 18 groups × 2 levels
  (buildings, aggregates) × 5 seeds × 5 folds = 900 units → about 11.1 GB (12.4 MB per unit on average, at most 19.2
  MB). The pipeline (series names, own-version scales, weather z-score means and s.d., configuration, seed, deep.py
  hash) adds a few kB per unit. Assumes the test refits keep the development fold's selected configurations (as LightGBM,
  D38 item 7). Google Drive space must be checked before the run; if it is short, the options are the author's (e.g.
  float16 copies at half the size, whose predictions would not be bit-identical, or weights for fewer seeds).
- **Amends:** D53 (decomposition definitions: the one-order effects become secondary; deep models: test folds only,
  instead of "deferred").


### D57 — NB4 test design frozen: Ridge; its test folds run once in the D51 run [method, evaluation, NB4]
- **Request or reason:** the author's Ridge decisions (2026-12-12), after F39 (D52 grid: 8 of 48 selections at the
  flat lower edge).
- **Decision 1 (author): NB4 test design frozen: Ridge.** The D52 α grid (20 values log-spaced, 1e-5 to 1e5); the
  selections of the rerun development fold (F39, `results/nb4_forecast/dev/runs/ridge_*.json`); one model per series;
  the series universe per fold (D43); targets and scoring sets as for LightGBM. The 8 lower-edge selections (α = 1e-5)
  stay: the selection score is flat there (F39).
- **Decision 2 (author):** the Ridge test folds 2018–2022 run once, for V0, V1 and V2, saving every fitted model and
  its feature pipeline for the swapped-input predictions (D53, D56). After the run: "test folds spent" for Ridge.
- **The agent's choice (the author left it open): queued in the same resumable run, not alongside.** The machine has
  4 cores (8 logical processors) and LightGBM runs 8 threads, so every logical processor is already busy; a second
  process, even at low priority, would take processor time, memory bandwidth and memory (about 4 GB of 16 GB free during
  the LightGBM fits) from it, and a slowdown of no more than about 5 % could not be ensured. Step 1 of the chain becomes
  `--families naive,ridge,lgbm --versions V0,V1,V2`; within each fold the order is naive, Ridge, LightGBM. Ridge thus
  finishes with the V0–V2 test folds of the other two families, before the LightGBM V3 steps.
- **Implementation (`tools/nb4_fold_run.py`, `run_ridge`):** the arithmetic of the development run
  (`tools/nb4_dev_run.py`): inputs filled by the seasonal naive (D06) with missing-value flags, Tao terms on the
  temperature z-scored over the fold's training years, own-version scale on the fold's training years; per series,
  columns standardised on its training rows, all 20 α from one SVD (`src/nb4_models.py`) and the selected column kept,
  so the development fold can be reproduced bit for bit. Saved per unit and fold: predictions
  (`data/interim/nb4_folds/pred/ridge_*.npz`), the model (`data/interim/nb4_folds/models/ridge_*_<fold>.npz`: per series
  mean, s.d., coefficients for every α, intercept; own scales; temperature mean and s.d.; the selected index) and the
  pipeline in the run file (`results/nb4_forecast/folds/runs/ridge_*.json`, with a hash of the model arrays). The
  settings of the naive and LightGBM units are unchanged (checked: the new code skips all 48 finished naive units and
  the finished LightGBM units by their hashes).
- **Gate (as D51 item 11):** the Ridge development fold must reproduce the D52 development predictions exactly, else
  the run stops before any test year. Checked before the relaunch on all 24 aggregate units and on Heat buildings
  h = 1 V0 (44 series): all exact (float32 equality).
- **Relaunch:** the running chain was stopped (its Python process, by PID) right after the unit
  `lgbm_E_building_da_V2_dev` had finished and been saved, so no fit was lost, and relaunched with the new step 1 (same
  launcher, WMI). Time added: about 13 h (development Ridge run 4,115 s, scaled by the training years of the five test
  folds); `tools/nb4_folds_progress.py` counts Ridge.
- **Not frozen:** N-HiTS and PatchTST (no test fold; D55 budget check pending).
- **Amends:** D51 ("Not frozen here: Ridge" no longer holds; the chain's step 1).


### D58 — Compute cut before any test score: two test folds (A, B), a light LightGBM V3 control, LightGBM seeds 0–1 [guide deviation, method, evaluation, compute, NB4]
- **Request or reason:** the author's compute cut (2026-12-12), made before any test score was seen. Reason: compute
  only (five yearly refits ≈ 30 training-years per unit, two folds ≈ 10).
- **Item 0 (stop; no test score seen):** the D51/D57 run was stopped at a unit boundary, 13:30:08 local, right after
  `ridge_C_building_da_V0_dev`; it was still in the development fold. Checked: no NB4 test-year prediction, model, run
  file or score exists for any model (naive, Ridge, LightGBM, deep): every file under `data/interim/nb4_folds/` and
  `results/nb4_forecast/folds/` is of the development fold (`_dev`), a search of `data/interim/` and `results/` for files
  of a 2018–2022 fold found none (NB3's test seeds are a different, earlier experiment), and the run log holds fit times
  and round counts only (no score; no line "== fold 2018"). Nothing had to be deleted. While the code was changed, the
  Ridge development fold ran alone (`--folds dev`; 13:30–14:01; all 48 Ridge units reproduced exactly).
- **Item 1 (author): two test folds instead of five [guide deviation; supersedes the yearly test folds of D07].** Fold
  A: train 2014–2017, test 2018–2019. Fold B: train 2014–2019, test 2020–2022. Development fold unchanged (train
  2014–2016, validate 2017); selected configurations unchanged; LightGBM refits use the development best iteration
  (3,000-round cap). Universe per fold: D43 on the fold's training years (`tools/nb4_universe.py`, folds "A" and "B";
  checked identical to the yearly folds with the same training years, 2018 and 2020; the existing rows unchanged).
  Scores per fold and per test year (2018, …, 2022). Every version gets the same folds. For every model: naives,
  Ridge, LightGBM, N-HiTS and PatchTST (the deep test-fold notebook, not built yet, uses A and B). Guide §8 and §17
  and D07 updated (guide v1.16).
- **Item 2 (author): LightGBM V3 control, light version [guide deviation].** No search: V3 reuses V1's selected
  configuration per (variable, level, horizon); seed 0 only; folds A and B; results labelled "control: V1
  configuration, one seed". The agent's reading of "the development best iteration" for V3, which has no search: one
  development refit with V1's configuration and seed 0, with early stopping on V3's own 2017 targets, as every other
  refit (`tools/nb4_dev_run.py --config-from V1 --seeds 0`); its best iteration is the number of rounds in A and B. The
  development-fold reproduction check runs for V3 as for every unit. Checked on the PV aggregates (configuration 7 =
  V1's; 772 and 620 rounds). **Confirmed by the author (2026-12-12):** V3 gets one development refit with V1's selected
  configuration, early-stopped on V3's own 2017 targets, and that round count is used in folds A and B.
- **Item 3 (author's rule; the outcome): LightGBM V0–V2 seeds 0–1.** Projection of all remaining CPU work
  (`tools/nb4_folds_progress.py`, 14:00 local), as a range: lower = every LightGBM fit at its development refit time
  (the machine running nothing else; `--alone`); upper = the fits measured in the fold run, some of which ran alongside
  other jobs and took 1.5–2.3 × the development time.
  - With seeds 0–2: 43.2–57.0 h, above 36 h, so seeds 0–1, as the rule says.
  - With seeds 0–1 (CPU hours left, lower–upper): LightGBM V0–V2 23.3–31.7; Ridge 3.3; naives < 0.1; LightGBM V3
    control 4.7–5.9; all 31.3–40.9 h. The run has the machine to itself, so the lower end is the more likely; the
    upper end is above 36 h. Recorded; the rule gives no further cut.
  - Ridge and the naives: no change (deterministic).
  - Deep test folds (`tools/nb4_deep_projection.py`, plan d58; Colab T4; 5 seeds; N-HiTS h = 1 and day-ahead,
    PatchTST day-ahead; Electricity and Cooling; buildings and aggregates; V0–V2): **8.91 GPU-h** at 1,000 steps (the
    yearly folds: 21.38): N-HiTS h = 1 2.62, N-HiTS day-ahead 1.70, PatchTST day-ahead 4.59. If D55 moves N-HiTS to
    3,000 steps: 16.56 (an upper bound: N-HiTS cost a × 3, a includes fixed costs). The development-fold projection of
    the same model was 16.13 against 15.82 measured.
  - Deep weight storage (D56): 18 groups × 2 levels × 5 seeds × 2 folds = 360 units × 12.4 MB ≈ 4.5 GB (was 11.1 GB).
- **Item 4 (kept, discarded):** kept: every development refit and saved model (`data/interim/nb4_dev/`), every
  development-fold reproduction of the fold run (48 naive, 48 Ridge, 24 LightGBM units finished, and the seeds saved
  in unfinished ones; all exact), the boosters and Ridge models of the development fold, the yearly-fold rows of the
  universe files and the yearly plans of the deep projection (cited in results_summary). Seed-2 development-fold
  reproductions (22 LightGBM units) are kept but no longer needed for the test folds. Discarded: nothing (no test-year
  file existed). Removed from the code: the yearly test folds of `tools/nb4_fold_run.py` (folds dev, A, B only).
- **Implementation:** `tools/nb4_fold_run.py` (folds dev, A, B; `--seeds`; the development fold keeps the D51 settings,
  so finished units are skipped by their hash, and a development unit finished with more seeds is kept; A and B:
  design "D58", evaluation years in the settings; predictions over the fold's test years); `tools/nb4_universe.py`
  (folds A, B; E^del counts per test year); `tools/nb4_dev_run.py` (`--config-from`, `--seeds`, `--levels`; the other
  units unchanged: dry run "keep" for all 144); `tools/nb4_deep_projection.py` (plans d58, d58_nhits3000; old plans
  unchanged); `tools/nb4_folds_progress.py` (D58 unit counts, projection per family, `--alone`);
  `tools/nb4_version_effect.py` (LightGBM seeds 0–1 for every unit). Checks: fold A spans 17,520 test hours, B 26,304
  (every test hour once, asserted); finished development units skipped with seeds 0–2 and with 0–1; LightGBM
  development reproduction exact with the new code (Heat buildings h = 1 and day-ahead V0, seeds 0–1).
- **Relaunch:** 14:02:34 local, detached (WMI launcher), chain: (1) naives, Ridge, LightGBM V0–V2 (seeds 0–1): the
  development fold of every unit, then A, then B; (2) the V3 control refits; (3) V3: development check, A, B
  (`data/interim/nb4_folds/chain.sh`; reference copy `tools/nb4_folds_chain.sh`).
- **Process note:** two of the agent's test commands started real development-fold work (13:42–14:02, alongside the
  Ridge run): LightGBM Heat buildings V0 (both horizons, seeds 0–1) and seed 0 of Heat buildings h = 1 V1, all exact
  reproductions and valid under D58; they are kept.
- **After the run:** "test folds spent" for naives, Ridge and LightGBM (D08), here and in the guide.
- **Amends:** D07 (test folds), D51 (folds; seeds 0–1; the V3 step), D53/D56 (the test-fold decomposition uses A and B;
  LightGBM seeds 0–1), D56 (storage estimate), D57 (folds).

