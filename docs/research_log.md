# Research log

One entry per work session: what was asked, what was done, key numbers, what is open.

---

## 2026-12-04 — P3 step 1: repository set-up
- **Asked:** start P3. Set up `heew-provenance-benchmark/` with the playbook layout, write `CLAUDE.md`, seed
  `docs/decisions.md` and `docs/findings.md` from the guide's seed entries, port the audit scripts into `src/audit/`
  and confirm they reproduce the audit's hash and §5.1 counts, check the HEEW and BDG2 licences. Commit and push after
  each step.
- **Done:** own git repository (checked `git rev-parse --show-toplevel`; the home folder is an unrelated repo),
  playbook layout, `CLAUDE.md`, `README.md`, `.gitignore`, docs skeleton. D01–D09 and F01–F10 written (F01–F10 cite
  `docs/HEEW_audit.md`). Planning documents copied in: `RESEARCH_PLAYBOOK.md`, `docs/research_guide.md` (v1.0),
  `docs/HEEW_audit.md`, `docs/HEEW_verdict.md`, `docs/HEEW_audit_prompt.md`, `docs/RESEARCH_AGENT_ROADMAP.md`.
- **Open:** step 2 (audit port and reproduction check), step 3 (licences).

## 2026-12-04 — P3 step 2: data fetcher, audit port, gate check
- **Done:** `tools/get_data.py` copies (or downloads from figshare) `HEEW-20250912.zip` into `data/raw/`, checks size,
  SHA-256 and the figshare MD5, extracts it all-or-nothing (153 CSV per folder), clones the authors' code at 3d8575f
  into `data/external/` and copies the paper PDF there. Audit scripts ported to `src/audit/` with path-only changes
  (D10). Ran a00 (301 s), a_paper_tables and a01–a09 (≈ 1 min), all exit code 0.
- **Gate (guide §17 P3): PASS.** Hash and size match; §5.1 table 36/36 cells identical; full provenance mask
  identical (F11). Output: `results/audit/repro_check.json`.
- **Open:** a05b (re-run of the authors' code, ≈ 23 min) then a05c, a10, a11 to rebuild the full report and compare
  every table with `docs/HEEW_audit.md`; licences (step 3).

## 2026-12-04 — P3 step 3: licences
- **Done:** HEEW figshare record (API): CC BY 4.0, v1 published 2025-11-01, one file `HEEW-20250912.zip`,
  244,469,660 bytes, MD5 `b3ad8aa2…cea9` = our copy. HEEW code: MIT. BDG2: GitHub LICENSE is CC BY-SA (header "4.0
  Unported", 3.0-style legal text; GitHub API `NOASSERTION`); Zenodo v1.0 release (10.5281/zenodo.3887306, 2020-06-10)
  is CC BY 4.0. Recorded in `docs/licences.md` and D11. `tools/get_data.py` now resets the clone's remote to the
  GitHub URL when cloning from a local copy.
- **Commands:** `curl api.figshare.com/v2/articles/28425647`; `gh api repos/hanjiang98/HEEW-dataset/license`;
  `gh api repos/buds-lab/building-data-genome-project-2/{license,contents/LICENSE,readme}`;
  `curl zenodo.org/api/records?q="building-data-genome-project-2"`.
- **Open:** BDG2 version choice (author, before NB6); full-report comparison after a05b.

## 2026-12-05 — P3 step 4: full audit rebuilt and compared
- **Done:** first ported a05b run failed when writing its comparison CSV (script-relative `out/` path, missed by the
  port); fixed to use `OUT` (D10 item 6) and re-run: authors' scripts 1,460 s + 119 s + 3 s + 2 s, exit code 0, then
  a05c, a10, a11. `tools/check_audit_repro.py` now also compares every report table and the whole text.
- **Result:** gate PASS; 79 of 82 tables identical, the 3 others differ only in run times and script line counts;
  8 changed lines in 1,822 after mapping the ported paths back (F11). `results/audit/repro_check.json`.
- **Open:** BDG2 version choice (D11, author). Next phase: P4 / NB1 (provenance mask as a module, flags Z/A/W,
  episode catalogue and figures).

## 2026-12-05 — BDG2 version pinned
- **Asked:** use Zenodo v1.0 for BDG2, then start P4/NB1.
- **Done:** D12; `docs/licences.md` updated with the Zenodo file name, size and MD5 (Zenodo API).

## 2026-12-05 — P4 / NB1: provenance mask, flags Z/A/W, episode catalogue, Tab 2, Fig 1–3
- **Asked:** start P4/NB1 (after the BDG2 pin).
- **Done:**
  - New modules:
    - `src/heew_io.py`: loading, plus a cache keyed by the hash.
    - `src/provenance.py`: codes 0–6 and flags Z, A, W.
    - `src/tcca.py`: the HEEW cleaning re-implemented with per-cell labels (D14).
  - Notebook generator `tools/make_nb1_provenance.py` builds `notebooks/NB1_provenance.ipynb`. Outputs are in
    `results/nb1_provenance/` (D13).
  - Fixes made during development:
    - the column named `aggregate` clashed with `DataFrame.aggregate` and was renamed `series`;
    - K1 was redefined from the 14 h all-empty run to the 15 h φ > 0.5 window (F15);
    - K4 now names the Cooling columns listed in the guide;
    - Fig 2 uses a log axis;
    - the Fig 3 K4 panel now shows 2014–2016, because the year first chosen held only deleted zeros.
- **Gate (guide §17 P4): PASS.** All 11 checks in `results/nb1_provenance/summary.json` are true:
  - codes vs the audit mask, and the §5.1 counts;
  - the cleaning re-implementation equals the published values for all 4 variables;
  - Z runs (§3.4), φ (§5.4), weather filled cells (§5.6) and deleted readings (§5.2) equal the audit.
  - Tab 2 and Fig 1–3 are written.
- **New:** D13, D14; F12–F18 (random draws, two deletion mechanisms, K1 correction, K4/K5/K7/K8 checks).
- **Open for the author:**
  - a rule in NB2 for the partial readings at the edges of campus-wide gaps (F15);
  - whether fill method (neighbour vs random draw) becomes a scoring stratum (F13).

## 2026-12-05 — Decisions for NB2 recorded (D15, D16); guide v1.1
- **Asked:** record two decisions, tagged [guide deviation], and update guide §2, §5, §6 (Eq. 2) and §10. The author
  numbered them D14 and D15. D14 was already used (cleaning re-implementation), so they are recorded as **D15**
  (boundary-hour flag B) and **D16** (fill-method groups, H1b). D-numbers are never reused.
- **Done:**
  - `docs/decisions.md`: D15, D16.
  - `docs/research_guide.md` v1.1:
    - §2: H1 restricted to interpolated fills; new H1b.
    - §5: row B; corrected K1 example; truth rule now excludes B.
    - §6: Eq. 2 with (1 − B); new Eq. 3b for G and B.
    - §10: K1 row corrected.
- **Implementation choice to review:** "active building" = the hour lies between the building's first and last
  valid raw Electricity reading (D15).
- **Not edited:** guide §7 (V1/V2 construction) does not yet state the B rule for aggregates; it is in §5 and D15.

## 2026-12-05 — NB2 part 1: campus-wide gaps, flag B, drop check (stopped for review)
- **Asked:** start NB2; before building V0–V3, report the B and gap-hour counts with episodes, and the drop check,
  then stop for review.
- **Done:**
  - `src/provenance.py`: new `valid_raw`, `active_span`, `campus_gap_flags` (Eq. 3b).
  - Generator `tools/make_nb2_versions.py` builds `notebooks/NB2_versions.ipynb` (part 1 only).
  - Outputs are in `results/nb2_versions/`.
- **Result:**
  - G = 19 h in 4 episodes, and B = 8 h (F19). The counts do not change with the definition of *active*.
  - The G hours equal the audit's φ > 50 % hours.
  - Drop check: 32 h on 24 days, 2 of them B (F20). Information only, no rule.
- **Stopped:** V0–V3 are not built, pending the author's review.

## 2026-12-05 — NB2 part 2: flag C (D17), data versions V0–V3 and HEEW-R (D18)
- **Asked:** add the author's definition of an active building to D15; update guide §7 (B and C) and bump it to v1.2;
  record D17 (campus-dip flag C, with `c_hours.csv` as evidence); build V0–V3 and HEEW-R (R1–R8, flags Z, B, C);
  gate: unit tests pass, every version rebuilt from the archive hash, data dictionary updated; then stop and report.
- **Done:**
  - `docs/decisions.md`: D15 (active building, author's decision), D17, D18 (the definitions §7 leaves open).
  - `docs/research_guide.md` v1.2: §5 (row C, truth rule), §6 (Eq. 2 with (1 − C), new Eq. 3c), §7 (V0–V3 rows,
    E^meas row).
  - `src/provenance.py::campus_dip_flags`; `src/versions.py` (R1–R8, V1/V3 aggregate rule, S-H-ESD with a
    closed-form periodic STL, build, content hashes); `tests/test_versions.py` (25 tests);
    `tools/rebuild_versions.py`; NB2 §4–8.
  - BDG2's cleaning notebooks were read for the V3 settings (F22).
- **Gate, first try failed:** the first rebuild check matched 93 of 94 arrays. The V2 weather column names were
  stored as an object array, whose bytes are pointers, so its hash changed between runs. Fixed (names stored as
  strings; `array_sha256` now refuses object arrays; 2 tests added), then NB2 and the rebuild check were re-run.
- **Result:** C = 23 h (F21). Truth cells are identical in V0–V2. V1 and V3 aggregates are missing in most hours
  under the literal §7 rule (F23). R5 removes 7 cells; 5 of them (BN078 Heat) need the author's eye check.
- **Open for the author:** the V1 aggregate rule (D18 item 5, F23); C at G hours (D17); V3 closer to BDG2's code
  (F22); the BN078 Heat R5 cells.
- **Stopped:** after the NB2 gate, for review.

## 2026-12-05 — D19–D22 after the NB2 review; guide v1.3; C-BDG2 and the BDG2 release check (stopped for review)
- **Asked:** record D19 (G hours leave the truth set; C not at G), D20 (EX members; strict Magg; V1 fold rule ≥ 50 %),
  D21 (R5 unchanged), D22 (V3 = C-BDG2, checked against BDG2's released files); update guide §5, §6 (Eq. 2), §7 and
  bump to v1.3; rerun the NB2 gate; report C, truth cells removed by G, EX, aggregate missing and Magg hours, the
  fold rule, and the C-BDG2 agreement; stop for review if the agreement is not near total.
- **Done:**
  - `docs/decisions.md` D19–D22 (D17 and D18 items marked superseded); `docs/research_guide.md` v1.3 (§5 rows G, C,
    EX and text; §6 Eq. 2 and 3c; §7 V1/V2/V3 rows, R5, E^meas and E^del rows).
  - `src/provenance.py::campus_dip_flags(G=…)`; `src/versions.py` (EX, `aggregate_rows`, Magg over non-EX members,
    `v1_aggregate_folds`, V3 via `src/cbdg2.py`); `src/cbdg2.py` (C-BDG2, ported from BDG2's notebooks and the R
    package source); `tests/test_versions.py` (31 tests); `tools/get_data.py --bdg2-only` (Zenodo v1.0, size and MD5
    checked); `tools/check_cbdg2.py`, `tools/diagnose_cbdg2.py`; NB2 generator (sections 4–8).
  - BDG2 release downloaded to `data/raw/bdg2/v1.0/` (git-ignored); MD5 matches the Zenodo record.
- **Problems:** the first NB2 rerun failed in its last cell (`groupby(...).aggregate` is a pandas method, not the
  column named `aggregate`); fixed in the generator and NB2 rerun from the start.
- **Gate:** NB2 all 63 checks true (6 min); 31 unit tests pass; rebuild from the archive hash: 306 CSV files match
  the archive, 98 of 98 arrays identical (`rebuild_check.json`).
- **Result:** C = 17 h; truth totals unchanged (F21, F24); EX: Cooling 11, Heat 25 (F24); V1 Cooling and Heat
  aggregates come back; Electricity and PV Total fail the V1 fold rule in every fold (F24). C-BDG2 vs the release:
  the release is the outlier-only output; 99.76–100 % of cells with a raw value agree, but we remove up to 12.6 %
  more cells; 88 % of the extra cells are in 140 columns the release did not clean, all starting after 2016-01-01
  (F25).
- **Stopped:** before NB4, for the author's review of the C-BDG2 agreement (D22, F25).

## 2026-12-05 — D23–D26; guide v1.4; C-BDG2 = outliers only with a MAD guard; D25 gate failed (stopped)
- **Asked:** record D23 (C-BDG2 and V3 = released cleaning, outliers only), D24 (MAD guard), D25 (gate on the columns
  the release cleaned: ≥ 99.5 % cells agree, ≥ 97 % removals found), D26 (region totals: V0 vs V2 on Magg); guide §3,
  §7 → v1.4; rerun the C-BDG2 check against the gate; rebuild V3 and rerun the NB2 gate; report V3 aggregates; if both
  gates pass, start NB3 on development seeds 100–104 only and stop after a smoke test.
- **Done:**
  - Commit 07005bb (before any rerun): D23–D26, guide v1.4 (§3, §7, and the §11 C-BDG2 row as a consequence of D23),
    F26 (BDG2's documented and released cleaning differ; the BDG2 paper itself not re-read), F27 (Electricity region
    total fully measured in 12,856 h), and the frozen list of the 140 uncleaned columns.
  - `src/cbdg2.py`: no zero rules in `clean_matrix` (kept as `documented_zero_rules`), `mad_guard` (D24);
    `src/versions.py` V3 = V1 + S-H-ESD removals, `shesd_guard`, V3 fold table; 3 new C-BDG2 tests (34 in
    `test_versions.py`); `tools/check_cbdg2.py` (D25 gate, `gate.csv`, informational `gate_unguarded.csv`);
    `tools/diagnose_cbdg2.py` (causes guard_D24, release_uncleaned); NB2 generator.
  - NB3 drafted while the checks ran (D27, proposed): `src/injection.py`, `src/cleaners.py`, `tests/test_injection.py`
    (7 tests, pass), `tools/make_nb3_injection.py`. **Not run; no seed used; no NB3 notebook or results.**
- **Problems:** one new unit test failed at first (its spike was smaller than a zero block, so the 2 % cap went to the
  zeros); the test was fixed, not the code.
- **Result:** the D25 gate **fails** (F28): pooled 99.81 % cells agree, 79.96 % of the release's removals found; only
  electricity passes. All remaining differences come from the D24 guard (282 columns, 91,073 removals) apart from 16
  margin columns. Without the guarded columns: 99.9998 % / 99.992 %. NB2: 67 checks true, 41 tests pass; V3 rebuilt;
  rebuild from the archive hash: 98 of 98 arrays identical.
- **Stopped:** for the author's review of the guard vs the gate (F28 options). NB3 not started.

## 2026-12-05 — D28 (no guard), D29 (NB3 choices), F29; guide v1.5; D25 gate passes; NB3 smoke test (seed 100)
- **Asked:** drop the MAD guard (D24 superseded) and rerun the D25 gate as stated; rebuild V3 and rerun the NB2 gate;
  record the finding that both pipelines go wrong on mostly-zero columns; accept D27 with nested masks, development
  years 2014–2017, hard-case tags and common-cell fill error; if both gates pass, run the NB3 smoke test on development
  seed 100 only and stop for review.
- **Numbers assigned:** D28 (guard dropped), D29 (NB3 choices), F29 (mostly-zero columns).
- **Step 1 (commit 67a11c2 before the rerun, then this commit):** guard removed from `src/cbdg2.py` (the condition is
  kept as the `rounding_level` diagnostic, plus `at_cap`); float64 path pinned; determinism test; check and diagnose
  tools report the residual by column kind. One crash on the first check run (`r.columns` is the DataFrame's index,
  not the `columns` field); fixed and rerun. **D25 gate passes** (99.994 % / 99.868 %). NB2: 71 checks true, 47 tests
  pass, rebuild 102 of 102 arrays identical. V3 changed in PV, Cooling and Heat (rounding-level columns now cleaned);
  the 50 % rule on V3 differs from V1 in 9 cells (C CN03 2020 new).
- **Step 2 (F29):** `tools/mostly_zero_columns.py` → `results/mostly_zero/`. Every HEEW θ = 0 column is also a
  rounding-level column for S-H-ESD; S-H-ESD's removals there are the column's highest values (HEEW 100 %, BDG2
  release 99.5 %), zeros only in two all-but-constant Cooling columns. The requested framing ("opposite directions",
  "rounding noise") is not what the counts show; flagged for the author in F29.
- **Step 3 (commit 280d340):** NB3 generator for D29 (all four variables, nested masks, 2014–2017, gap tags,
  common-cell FE with an information table for long gaps); NB3 methods section.
- **Step 4 (NB3 smoke test, seed 100 only):** NB3 run in 31 min, 50 checks true. A numpy warning in the scale
  function printed the kernel's temp path into the notebook; the generator now silences it and the notebook was run
  again; run 2 reproduced run 1 (same mask hashes and output tables). Seeds 101–104 and test seeds 0–9 not run.
  F30: common cells exist only in gaps ≤ 3 h; C-HEEW's false-outlier rate is ~0 by construction; C-BDG2's is
  0.32–1.75 %; the holiday tag has < 200 gaps at 0.5 % and 2 %.
- **Stopped:** for the author's review (F29 wording; F30 limits; targeted placement after seeds 101–104).

## 2026-12-05 — F29 rewritten (scale collapse); D30–D33 (E^rep and H2, VRR, fill-error reporting, holiday rule); development seeds 100–104
- **Asked:** rewrite F29 as "scale collapse"; add the evaluation set E^rep and update H2; rename and redefine the
  false-outlier rate as the valid-reading removal rate (VRR); report fill error as main results A (short gaps) and B
  (all gaps), with truth > 0 and PV daytime; state the holiday rule; run development seeds 101–104 and report pooled
  results (mean ± s.d. over seeds 100–104), then list the frozen NB3 settings. Test seeds 0–9 not run.
- **Numbers assigned:** D30 (E^rep, H2), D31 (VRR), D32 (fill-error reporting), D33 (holiday rule), F31 (development
  seeds). F29 keeps its number (rewritten in place).
- **Step 1 (F29):** rewritten with the author's statement. The counts are unchanged. One qualification kept: "none
  are zeros" holds for BDG2's release and for HEEW except two Cooling columns that are ≥ 99.97 % zeros (BN055,
  BN110), where 2,925 of the removed cells are zeros (they are among those columns' highest values).
- **Step 2 (D30, E^rep and H2):** `rep_cells`, `rep_aggregate_hours` in `src/versions.py`, 3 unit tests,
  `tools/evaluation_sets.py` → `results/evaluation_sets/`. 129,011 building cells. Guide v1.6: §2, §7, §12. A shell
  heredoc first wrote two guide lines with a tab in place of `\t` of `\text`; repaired before the commit. Open point
  for the author: H2(b) scores V0-trained models on E^rep, but E^rep is "scored only for models trained on V1 or V2".
- **Step 3 (D31, VRR):** guide §11, §12, §16, §17; reference cells counted by `tools/evaluation_sets.py`
  (`vrr_reference_counts.csv`). D27, D29 and F30 keep their wording with a pointer to D31. Two speed-ups for the
  development seeds, output unchanged: C-snaive vectorised (0.3 s instead of 47.5 s on the Electricity matrix;
  identical output, and a unit test against the first loop implementation), and `injection._first_rate` takes the
  mask sizes computed once instead of summing each mask for every event.
- **Step 4 (D32, fill-error reporting):** guide §11, §12. NB3 generator rewritten for the development seeds 100–104:
  two passes (masks and tags for all seeds, then the holiday decision of D33, then cleaners and measures per seed),
  main results A and B, truth > 0, PV daytime (measured-PV climatology), VRR with its split, realised rates, pooling
  (mean ± s.d. over seeds), and a check that seed 100 reproduces the smoke run's mask hashes. The generator also holds
  the D33 targeted placement (`src/injection.py::inject_targeted`, `mask_from_gaps`; 2 unit tests; 55 tests pass).
  One new test failed at first (its fixture had room for only about 21 non-touching holiday gaps, it asked for 25);
  the fixture was fixed, not the code. A dry run of the notebook code on seeds 100–101, PV only, output in the
  scratch folder, ran before the commit.
- **Step 5 (D33, holiday rule):** the rule recorded before the run, with the design of the targeted placement and its
  alternatives; guide §11. A first count from the masks alone (scratch script, the same functions as NB3) gave pooled
  holiday gaps at 0.5 % below 200 for every variable (E 119, PV 165, C 174, H 192) and ≥ 538 at 2 % and 8 %; the
  official decision is NB3 §5's.
- **Step 6 (development seeds 100–104):** NB3 run in 76 min, 365 checks true. A dry run of the notebook code (seeds
  100–101, PV only, scratch folder) first hung: the harness script had no `if __name__ == "__main__"` guard, so the
  C-BDG2 process pool's spawned children re-ran it on Windows; the stuck process was stopped and the harness fixed (the
  notebook itself was not affected). The dry run then found one check that assumed five seeds
  (`targeted_pooled_holiday_ge_200`); a per-seed check was added and the pooled one applies only to a full run. Seed
  100 reproduces the smoke run's masks, fill errors and coverage exactly. D33 result: targeted placement at 0.5 % for
  all four variables. F31 recorded; the `smoke_*` files are replaced by `dev_*` (smoke files at commit 2add930).
  Frozen-settings list in `docs/methods.md`. Test seeds 0–9 not run.
- **Stopped:** for the author's review. Open: H2(b) vs "E^rep scored only for V1/V2" (D30); confirm the frozen NB3
  settings; PV daytime definition for Eq. 7 (D32, proposed).
## 2026-12-06 — D34–D36 (scoring rule, PV daytime, NB3 settings frozen); NB3 test seeds 0–9; NB4 design and smoke test
- **Asked:** score every training version on E^rep and E^del against raw values; one PV daytime definition; confirm
  the NB3 settings 1–13 plus 14 (result B split by C-HEEW fill method); run the NB3 test seeds 0–9 once and record
  them spent; start NB4 on the development fold (design as a proposed decision; LightGBM smoke test). Test folds
  2018–2022 not run.
- **Step 1 (D34):** guide v1.7: H2(b), §7 E^del and E^rep rows, §12. D30's open point marked settled.
- **Step 2 (D35):** the NB3 PV daytime climatology also defines daytime for Eq. 7; guide §6, §11, §12.
- **Step 3 (D36, NB3 settings frozen):** settings 1–13 confirmed, 14 added (result B split by C-HEEW fill method);
  guide v1.8 (§11); methods.md: the 14 settings, numbered as confirmed, and the note that C-HEEW's VRR on code-3 cells
  is close to circular on HEEW. `src/cleaners.py::run_c_heew` returns TCCA's per-cell labels and the −1 mask,
  `heew_fill_method` maps them to the four groups (2 unit tests; 55 tests pass). The NB3 generator now has
  `--phase dev|test` (same code path): the test phase reads the development-phase files, checks that its gap model and
  PV daytime table equal them and that the holiday targeting equals the D33 result, adds the fill-method split and the
  paired Wilcoxon tests, and refuses to run if `test_summary.json` exists. The development notebook is not
  regenerated or re-run (executed at 8fd13cd); regenerated to a scratch file, its code differs from the executed one
  only by the phase switch, the fill-method split, the Wilcoxon cell and renamed checks. A dry run of the test-phase
  code on development seeds 100–104 (PV and H, without C-BDG2, output in the scratch folder; no test seed) ran before
  the commit; with all four variables, the recomputed gap model equals `gap_model.json`. The dry run (6 min) passed
  every check but one: Heat CN02 at 8 % stopped short of its target in 2 of 5 seeds (redraw limit, 2014–2022
  years). Settings unchanged; the test phase reports such groups instead of failing (D36). The fill-method shares add
  up to 1 and the Wilcoxon table is filled (330 tests; with 5 seeds no p < 0.0625 is possible).
- **Step 4 (NB3 test seeds, D37, F32):** `notebooks/NB3_test_seeds.ipynb` executed once (2026-12-06, 165 min;
  2,045 checks true). Heat CN02 at 8 % stopped short of its target in 5 of 10 seeds (6.03–6.58 %; redraw limit, D36),
  reported in `test_summary.json` and not repaired. D37 records the test seeds as spent. F32: the development-seed
  pattern holds on the test seeds. C-HEEW beats the seasonal naive on gaps up to 24 h at every rate (p ≤ 0.020). It
  is worse on gaps > 24 h in Heat and Electricity. The fill-method split traces most of that to the random draw
  (Heat > 24 h at 8 %: 55.6 % of cells, FE 4.44 vs 1.52). A first draft of F32 overstated the dev/test agreement and
  the ±1 h ranking in PV; both were checked against the files and corrected before the commit (7 of 216 C-snaive rows
  and 7 of 81 C-lin rows change direction, all at small differences or test p ≥ 0.105 for C-snaive).
  `docs/results_summary.md` has the new section "NB3 — test seeds 0–9" (built by a scratch script from the
  `test_*` files, with a whole-result table added). Tab 5 now points to the test files.
- **NB3 post-hoc reporting (D39; F32 revised):** the author asked for three additions after the test seeds:
  - **Holm.** No FE-mean test reaches Holm p < 0.05 (smallest 0.053 in result A, 0.088 in result B). With 10 seeds
    the exact Wilcoxon floor is 0.00195, so this cannot happen in families of ≥ 26 tests. Only 18 FE-median tests
    (C-HEEW vs C-lin, 8 %, result A) reach 0.047. F32 now states differences as seed counts and lists the 7 claims of
    its first version that no longer hold.
  - **Counterfactual.** Replacing C-HEEW's random draws by C-snaive closes 79–155 % of the Electricity > 24 h gap and
    95–98 % of the Heat > 24 h gap. With the ±24/168/720 h fills also replaced, Heat equals C-snaive within 0.004.
  - **Real vs injection.** The random draw makes 36–48 % of real fills against 0.2–19.7 % of injected cells, and the
    real share is higher within every bin of ≥ 2 h. In 59–100 % of real random draws, the cell 720 h later was also
    removed or missing (error codes in E and C, readings above θ in PV and H); the injection likely understates
    C-HEEW's error on real fills.
  - **Checks and timing.** `tools/nb3_posthoc.py` takes about 25 s, uses no mask and has 14 checks true. It ran while
    the NB4 smoke test was executing, which adds a little load to the NB4 runtime measurement.
- **Step 5 (NB4 on the development fold; D38 proposed, F33):**
  - **Code.** `src/forecast.py` holds the version inputs and targets, the h = 1 and day-ahead samples and features,
    the own-version and guide scales, the 20 LightGBM configurations (seed 38) and the MASE table. It has 10 unit
    tests, including the no-look-ahead test; all 65 repo tests pass.
  - **Notebook.** `tools/make_nb4_forecast.py --stage smoke` generates `notebooks/NB4_smoke.ipynb`.
  - **Smoke run.** LightGBM, Electricity buildings, h = 1, V0 and V1, development fold, full protocol (20
    configurations, seeds 0–4).
    - It took 23,525 s (6.5 h) on 8 threads, with 6 checks true and no test year used.
    - The NB3 post-hoc script ran concurrently for about 25 s.
  - **Scores.** E^all 0.412 (V0) vs 0.619 (V1); E^meas 0.408 vs 0.419; E^rep pooled 167.6 vs 44.1; E^del has no 2017
    cell with a scoring scale.
  - **Diagnostics.** `tools/nb4_smoke_diag.py` reads only the saved files. BN139 carries 91.5 % of V1's E^all excess:
    it has 635 raw readings of 47–664 times its scale, which TCCA replaced and V1 keeps (F33).
  - **Correction.** `smoke_per_series.csv.gz` holds seed 0 only. The diagnostics were first labelled "mean over
    seeds", then corrected, with a check that their seed-0 mean equals `smoke_scores.csv`.
  - **D38's open points** (for the author):
    - the 3,000-round cap binds for 16–17 of 20 configurations;
    - compute: about 3.3 h per version, which projects to about 46 h for the LightGBM development fold of Tier A/B
      buildings;
    - the series mean is sensitive to one building;
    - E^del is empty on the development fold;
    - 2017 is not out-of-sample.
  - **Stopped for the author's review.** Test folds 2018–2022 were not run.

## 2026-12-06 — Review of the NB4 smoke test: gross-fault candidates (F33 revised, F34); D40 (D38 accepted with changes); Chronos-Bolt deferred
- **Asked:**
  - Investigate BN139 and two candidate gross-fault rules on every building and variable before any R5 change
    (analysis only; V1 stays the raw arm).
  - Accept D38 with changes a–e: keep the round cap; a 30 % search subset; the median as headline; a resumable Colab
    loop with a compute estimate; a Chronos-Bolt timing check.
  - Update F33. The NB4 grid does not start.
- **Gross faults** (`tools/gross_fault_rules.py`, 13 s, 14 checks true; F34):
  - **First run.** It stopped on a check of mine ("code 3 is valid raw"): one Electricity code-3 cell is a sentinel
    ≥ 1e7. Code 3 only needs raw > −0.01. The check now tests that condition and counts the sentinel.
  - **BN139.** 5,151 code-3 readings of 9.3–179.3 kW, against a usual reading of about 1.2 kW; TCCA θ = 9.3 kW.
    - None is above the CN04 total (median share 8.2 %).
    - CN04 steps up and down with them: +98.2 / −94.8 kW beyond its usual change at the same hours, against BN139's
      +87.6 / −79.3 kW.
    - I first compared the run ends without matching the hour of day. That gave an apparent mismatch (CN04 −15.5 kW).
      The hour-matched comparison removes it, and the docs use only the hour-matched numbers.
    - The docs do not call these readings faults (author's instruction).
  - **Rule A.**
    - Electricity: 62 cells, at dips of the community total.
    - PV: 5,949 cells where a building is nearly the whole community PV total.
  - **Rule B.**
    - Electricity: mostly code 3 in BN139 and BN121.
    - Heat: 3,230 of its 3,401 flags come from two columns with IQR = 0.
  - **Figure.** Fig S-bn139: the first render had the legends and the θ label over the data; they were moved.
- **D40.**
  - **Search subset.** `forecast.search_subset` (2 tests; 67 tests pass); subsets in
    `results/nb4_forecast/search_subsets.csv`. The universe was first "≥ 1 valid raw reading" (Heat: 69 buildings);
    it is now "≥ 1 positive reading in 2014–2016" (Heat: 63), because zeros-only columns carry no load. Guide §8 says
    45 Heat and 89–91 Cooling buildings, so the counts are left as an open point.
  - **Environment for Chronos and statsforecast.**
    - Installing chronos-forecasting into the main Python would have upgraded shared packages, including
      huggingface_hub 0.22.2 → 2.6.0. It went into a separate venv with `--system-site-packages` and the repo's pins
      as constraints.
    - transformers 5 needs torch ≥ 2.6, so the venv has chronos-forecasting 1.5.3 + transformers 4.49.0. statsforecast
      2.1.1 is in the same venv.
    - The stored Hugging Face token had expired. The public model was fetched without sending it
      (`HF_HUB_DISABLE_IMPLICIT_TOKEN=1`); the token was not changed.
  - **Chronos-Bolt timing** (7 issue days, 1,638 contexts per option): base with a 2,048 h context 143.5 ms per
    context; base with 512 h 28.4 ms; small 30.0 ms. h = 1 makes every option exceed 4 h (50–255 h for both horizons
    and V0–V2), so Chronos-Bolt is deferred. Sanity MASE 0.568–0.589 against 0.793 for the daily naive (7 days).
  - **Compute estimate** (`tools/nb4_compute_estimate.py`, 5 min): LightGBM 24 h on the development fold and 112 h on
    the test folds; Ridge under 1 h. MSTL + AutoETS cannot run as proposed:
    - `forward()` refits;
    - about 966 h for day-ahead alone;
    - the annual season is invalid with windows of ≤ 52 weeks and costs up to 107 s per fit.
    These are open points in D40.
- **Stopped for the author:** the R5 choice (F34), MSTL protocol, Cooling/Heat counts, aggregate subsets and the
  machine for LightGBM.

## 2026-12-06 — Decisions on F34 and D40: D41–D45 (R5 unchanged; MSTL + AutoETS dropped; universe per fold and E^del split; search and compute); NB4 development fold
- **Step 1 (D41):**
  - R5 stays unchanged and V2 is not rebuilt. Rules A and B are rejected.
  - F29 gets rule B's IQR = 0 failure as a third instance of scale collapse.
  - F33: BN139's status is undetermined, and the V1 penalty there is evaluation contamination.
  - The BN139 sensitivity check for NB5 is pre-stated (guide v1.9, §15 (g)).
- **Step 2 (D42, guide deviation):** MSTL + AutoETS dropped on the D40 timing evidence (about 966 h for day-ahead
  alone; the annual-season option was invalid). Ridge on Tao's vanilla benchmark terms is the classical baseline.
  Guide §8 and §15 updated.
- **Step 3 (D43, guide deviation):** series universe per fold (`tools/nb4_universe.py`), counts per fold and variable.
  - The guide's 89–91 / 45 counts are confirmed as published-file counts.
  - E^del is split into E^del-col and E^del-cell; guide §7, §8 and §12 and D34 updated.
  - Found: no version holds EX columns (V1–V3 mask code 4), so E^del-col is empty for every training version.
    Raised with the author (options in D43).
- **Step 4 (D44):** aggregates search on all their series; buildings keep the fixed 30 % subset. `search_subsets.csv`
  rewritten (building rows unchanged).
- **Step 5 (D45):**
  - LightGBM seeds 0–2, deep models 0–4. Naive, Ridge and LightGBM run here as one resumable loop.
  - The Colab GPU timing check for N-HiTS and PatchTST is prepared: bundle, hash manifest, sync, resumable
    notebook, pull and projection.
  - Locally, neuralforecast 3.0.2 and ray 2.38.0 were installed in the separate environment.
  - A CPU code check found that N-HiTS's per-window scaling of exogenous columns blows up binary columns; the
    scaler is set to "identity" (D45 a).
- **Step 6 (D38 accepted with D40–D46; D46):** the development-fold loop (`tools/nb4_dev_run.py`) started: the naive
  and Ridge units finished, then LightGBM Electricity buildings h = 1 V0 (73 min). Paused by the author's D47
  decision (next entry).

## 2026-12-06 — D47: V1–V3 keep the valid raw readings of code 4 cells (D43 open point, option a); rebuild; reruns by hash
- **Step 1 (pause):** the loop was stopped once `lgbm_E_building_h1_V0` had finished (97 units finished; the next unit
  had saved no progress). Each unit now carries an input-array hash. The 97 finished units (and the LightGBM
  progress file) were stamped with the hash from the version files they ran on, before the rebuild. A copy of those
  files is in `data/interim/versions_pre_D47/` (git-ignored).
- **Step 2 (D47, guide deviation):** `src/versions.py`: V1 sets NaN only for invalid raw and Z (E, PV); V2 no longer
  treats code 4 as missing. Guide v1.10 (§5, §7, §8, §12); D20, D34 and D43 amended. NB2 gains 20 D47 checks and
  `code4_cells.csv`. The report scores E^del-col for V1 and V2 (scope V1V2) and writes V0's coverage result. EX
  columns have no M = 1 cell, so their scale uses their valid raw readings (D47 e, the agent's choice, for review).
- **Step 3 (rebuild and gate):** NB2 re-run: 91 of 91 checks true; 72 unit tests pass; rebuild from the archive 102
  of 102 arrays identical. `tools/d47_compare.py`: V0, the flags, `r5_outlier` and V3's S-H-ESD arrays are
  byte-identical, so NB3 and F29 are unaffected; the smoke test (F33) is unaffected (its 139 buildings do not include
  BN142, the only Electricity code 4 cell up to 2017). Search subsets and E^rep counts re-run, unchanged.
  - Counts, the fold-rule table and the E^del counts per evaluation year are in results_summary ("D47 rebuild").
  - The fold rule changes in two cells: V1 Cooling Total 2020 and V3 Cooling CN03 2020 now pass.
  - Rerun plan (dry run): 32 naive and Ridge units (Electricity aggregates; Cooling buildings and aggregates; Heat
    buildings; V1 and V2 only). Electricity building inputs did not change on the development fold.
- **Step 4 (resume):** the loop was resumed; the 32 changed naive and Ridge units were rerun (Ridge: 86–92 s per
  Cooling building unit, 59–63 s per Heat building unit), then LightGBM continued. A code-check run of the report
  (naive and Ridge) showed zero naive error on the Cooling E^del-col series: every Cooling EX cell in the evaluation
  years is a raw 0, and most Heat EX cells are (F35, options for the author). `edel_split_counts.csv` now counts zero
  cells; the gzip outputs of the universe tool and the report are byte-stable on re-run.

## 2026-12-06 — D48: zero-scale guard; E^del-col as coverage first, accuracy on positive raw cells; truth > 0 rows
- **Request:** the author's decisions on D47 e and F35, stated before the development-fold report.
- **D48 (guide deviation; guide v1.11: Eq. 7, §7, §12):** D47 e accepted with a guard (a zero-scale series is left
  out of MASE and counted, per fold and variable); E^del-col reported as coverage first and scored only on cells with a
  positive raw reading, with the cell count ("no positive cells" for Cooling); Heat and Cooling also scored on truth
  > 0 cells; PV daytime nMAE as the secondary row. Amends D34, D35 and D47.
  - Reading flagged for the author: the PV headline row is MASE on all cells (night included); the guide had only the
    daytime nMAE for PV. Both rows are computed.
- **Code:** `src/forecast.py` (`weekly_scale_parts`, `scale_status`; one new unit test; 73 of 73
  unit tests pass); `tools/nb4_universe.py` (evaluation-scale status per fold, positive E^del-col cells, EX-column years and
  Q75); `tools/nb4_dev_report.py` (rows by subset, metric, role and status; `coverage_E_del_col.csv`;
  `series_left_out.csv`).
- **Results (counts):** Cooling BN055 and BN105 have a zero evaluation scale in every fold; no EX column in any
  universe does. Positive E^del-col cells: Cooling 0 in every evaluation year; Heat 21,683 (2017) to 7,198 (2022).
  Cooling EX columns are positive only in 2014–2016; 10 Heat EX columns are positive in an evaluation year. Q75 = 0
  for every EX column. F35 extended; results_summary "D48".
- **Code check:** the report ran on the units finished so far (naive, Ridge, part of LightGBM); its 6 checks were
  true. Its outputs were deleted, not committed.
- **Loop:** the development-fold loop kept running in the background (LightGBM; it does not read the changed files'
  new functions, and its settings and input hashes are unchanged). The report runs when it finishes; test folds are
  not run.
- **PV labels (author, same day; D48 amended):** the daytime nMAE (D35) stays PV's headline; MASE on all cells (night
  included) is PV's secondary row, labelled "includes night zeros". Only the labels changed
  (`tools/nb4_dev_report.py::row_specs`); guide §12 and Eq. 7 (v1.11) say the same; D35 note and D48 item c updated.

## 2026-12-07 — NB4 development loop: standby pause; runtime flag in the report

- **Observation:** in `lgbm_C_building_da_V2`, search configuration 5 took 21,504 s (1,322 rounds); the other
  configurations of the unit took 21–75 s, and configuration 5 took 27 s (V0) and 29 s (V1). The System event log
  (Kernel-Power 506/507) has the machine in Modern Standby from 01:27:55 to 06:31:44 UTC on 2026-12-07 (5.1 h), inside
  that configuration's interval. Earlier standby intervals (2026-12-06) overlap units that ran at their usual speed,
  so standby alone does not identify a pause; the cause of this one is not established. A trial script that subtracted
  every standby overlap from the unit times was written, found to mislabel normal-speed units, and deleted (not
  committed).
- **Keep-awake:** a helper process outside the repository holds `SetThreadExecutionState(ES_CONTINUOUS |
  ES_SYSTEM_REQUIRED)` until the loop log reports "loop finished" or an error, or the loop process ends; no power
  setting was changed (`powercfg /requests` lists it under SYSTEM).
- **Report change (`tools/nb4_dev_report.py`):** `runtime_s` stays the recorded wall time. A LightGBM search
  configuration or refit seed is listed in `runtime_outliers.csv` when it took more than 10 times the median of the
  same item in the other versions of the same variable, level and horizon, and more than 600 s above it (the 600 s
  floor keeps out short aggregate fits that ran more rounds). `runtime.csv` gains `flagged_excess_s`; `summary.json`
  gains `runtime_h_per_family_without_flagged_excess`, `runtime_note` and `runtime_outliers`. A trial run on the units
  finished so far flagged none (the slow unit had not finished); all 6 checks true; outputs deleted.
- **Colab bundle (D45 timing):** synced with `tools/nb4_deep_bundle.py --sync "G:/My Drive"` (Google Drive for
  desktop on G:, the author's choice) to `G:\My Drive\heew-nb4-deep\` (5 files: bundle_E_V0_dev.npz and .json,
  deep.py, NB4_deep_timing.ipynb, manifest.json). A first copy in `C:\Users\Dell\My Drive\heew-nb4-deep\` was
  deleted at the author's request. CLAUDE.md and `tools/nb4_deep_bundle.py` now give G:; `tools/nb4_deep_pull.py`
  looks in G: first. The author runs the notebook on a Colab GPU.

## 2026-12-07 — NB4 development fold finished; report (F36); test folds not run

- **Loop:** finished at 10:27 UTC ("loop finished in 70227 s" for the run resumed after D47; 144 units: seasonal
  naive, Ridge, LightGBM × E, C, H, PV × building, aggregate × h = 1, day-ahead × V0, V1, V2). No error. The keep-awake
  helper released when the loop ended.
- **Report:** `tools/nb4_dev_report.py` run on the 144 units; all 6 checks true. Two changes to the script first:
  the E^del-col coverage status now reads "no E_del_col cells" before "no series, not forecastable" (Electricity and PV
  V0 were mislabelled), and it writes `tables.md` (the report as markdown tables). Outputs committed in
  `results/nb4_forecast/dev/`.
- **Finding:** F36 (results_summary "NB4 — development fold"). Four open points for the author: the LightGBM round cap,
  the Ridge α grid, the name and design of the V0 vs V1/V2 comparison (inputs change with the version), BN088 in the
  Heat E^del-col mean.
- **Not done:** the test folds (2018–2022) were not run; waiting for the author's review. The Colab GPU timing of
  N-HiTS and PatchTST (D45) waits for the author's run (bundle in `G:\My Drive\heew-nb4-deep\`).

## 2026-12-07 — Colab timing notebook: install failed on Python 3.13; ray pin 2.45.0

- **Error (author's first Colab run):** the second cell stopped at `import neuralforecast` with "No module named
  'pytorch_lightning'". Colab's runtime is now Python 3.13. ray 2.38.0 (the D45 pin) has no Python 3.13 wheel (PyPI:
  cp39–cp312 only; the first ray release with a cp313 wheel is 2.45.0, 2025-04-29), so the second `pip install` (the
  dependencies, ray included) installed nothing. The first cell printed pip's error but did not stop.
- **Checks (2026-12-07):** neuralforecast 3.0.2 imports ray at module level (`core.py` → `common/_base_auto.py`: `ray.air`,
  `ray.tune`, `ray.tune.integration.pytorch_lightning.TuneReportCallback`, `ray.tune.search.basic_variant`); all four
  are in ray 2.45.0's source (GitHub tag `ray-2.45.0`). ray 2.45.0's `tune` extra needs pyarrow ≥ 9 (2.61.0 needs
  ≥ 23). coreforecast 0.0.20 has a cp313 wheel; utilsforecast, pytorch-lightning, optuna and neuralforecast 3.0.2 are
  pure-Python wheels. The runs do not use ray.
- **Change (`tools/make_nb4_deep_timing.py`):** Colab installs `ray[tune]==2.45.0`; a failed `pip install` stops the
  first cell with pip's error; the first cell imports neuralforecast, pytorch-lightning and ray and prints their
  versions; `summary.json` records the ray version. Local check of the code path (neuralforecast environment, smoke
  mode): the imports pass and ray 2.38.0 is recorded; the finished smoke runs were skipped as before.
- **Drive:** the old notebook in `G:\My Drive\heew-nb4-deep\` (identical to the previous generated file) is replaced
  by the new one; the bundle files are unchanged (same hashes).

## 2026-12-07 — Colab timing notebook: CUDA out of memory in the first N-HiTS h = 1 fit; windows built on demand

- **Error (author's second Colab run, T4, 14.56 GiB):** the first run (N-HiTS, h = 1, search subset) stopped in
  `nf.fit` with "CUDA out of memory. Tried to allocate 17.74 GiB" in neuralforecast's `_create_windows` (train step,
  `windows.flatten`). For each training step, neuralforecast 3.0.2 builds every window of the batch's series before it
  samples 1,024: 32 series × 25,968 windows (2014–2016, step 1) × 337 hours × 17 columns (y, available mask, 7
  calendar, 7 weather, filled) × 4 bytes = 19,042,646,016 bytes = 17.74 GiB, the amount asked. Day-ahead (step 24) needs
  about 1/24 of that.
- **Change (`src/deep.py`):** `_create_windows_lowmem`, a copy of the library's `_create_windows` (same cut-offs,
  padding and training-window filter, the filter counted with a cumulative sum of the available mask), returns a
  `_Windows` object. It builds only the windows neuralforecast indexes (1,024 per training step; inference chunks in
  validation and prediction). `make_model` uses it by default (`lowmem=False` gives the library's code) and asserts
  neuralforecast 3.0.2. The configuration is unchanged (batch 32 series, 1,024 windows). The notebook is unchanged;
  the bundle hash changes with `deep.py`.
- **Checks:** `tests/test_deep_lowmem.py` (neuralforecast environment, CPU): N-HiTS (future and historical exogenous
  columns) and PatchTST, h = 1 and day-ahead, 3 series in batches of 2, a block without targets: identical
  predictions and training and validation loss trajectories from both codes; window indexing equal to the library's
  flattened tensor. 5 tests OK; main suite 73 tests OK (5 skipped without neuralforecast). Full-size CPU check
  (42-series search subset, N-HiTS h = 1, 2 steps, validation and 2017 prediction): peak RAM 1.82 GiB, predictions
  all finite.
- **Drive:** `deep.py` and `manifest.json` synced to `G:\My Drive\heew-nb4-deep\` (hashes checked); the notebook and
  bundle files unchanged.

## 2026-12-07 — NB4 deep timing on a Colab T4: finished; outputs pulled; projection (F37)

- **Run:** the author ran `NB4_deep_timing.ipynb` on a Colab T4 after the two fixes above (session restarted, Run
  all). All 8 runs finished: N-HiTS and PatchTST × h = 1, day-ahead × 42 and 139 buildings; 1,000 steps each.
  `summary.json`: Python 3.13.16, torch 2.14.1+cu130, CUDA 13.0, neuralforecast 3.0.2, pytorch-lightning 2.6.6,
  ray 2.45.0.
- **Pull:** `tools/nb4_deep_pull.py` checked the bundle hash and the GPU, copied the 8 run JSONs and `summary.json`
  to `results/nb4_forecast/deep_timing/`, the predictions to `data/interim/nb4_deep/pulled/` (git-ignored) and the
  executed notebook to `notebooks/`, and wrote `timing_fits.csv`, `projection.csv` and `projection.json`.
- **Privacy fix (`tools/nb4_deep_pull.py`):** Colab writes per-cell metadata with the account's display name and
  user id into the notebook. The pull now drops Colab's cell metadata (`executionInfo`, `outputId`, `colab`) and
  asserts that no such field is left; the outputs are kept. The first pull's copy was overwritten before any commit.
- **Result:** F37 and results_summary ("NB4 — N-HiTS and PatchTST timing check"). Projection on one T4: 48.32 h
  (development fold) and 36.44 h (test folds); PatchTST 72.8 %. Sanity: 2017 E^meas MASE median 0.401–0.780 against
  0.946 for the daily seasonal naive. Three open points for the author (deep-model scope, step budget, one
  configuration per model).
- **Not done:** no deep-model grid run; no test fold run.

## 2026-12-07 — D49: deep-model scope, aggregates reuse the building configuration, 1,000-step budget; re-projection above 35 GPU-hours, stopped

- **Decision (author, on F37):** D49 (guide deviation): N-HiTS Tier A at both horizons, PatchTST Tier A day-ahead
  only; the deep search runs at building level and the aggregates reuse the chosen configuration (refits, seeds 0–4);
  1,000 steps for every deep fit with the best step and the last-100-step slope recorded, results labelled
  "budget-capped"; re-project, and prepare the Colab development-fold loop only if the total is ≤ 35 GPU-hours.
- **Code:** `src/deep.py::budget_stats` (3 unit tests, numpy only; main suite 76 tests OK, 5 skipped without
  neuralforecast); `tools/nb4_deep_projection.py` (timing model of `tools/nb4_deep_pull.py`; check: its building rows
  for the D49 scope equal F37's, development 13.99 h and test folds 10.97 h).
- **Result (results_summary, "NB4 — N-HiTS and PatchTST timing check"):** 37.51 GPU-hours (development 16.13, test
  folds 21.38) > 35, so the loop was **not** prepared. With 10 configurations: 32.37 (development 10.99; the test folds
  do not change). The test folds are 57 % of the total; their aggregates alone are 10.42 h. "Total" read as
  development + test folds (as F37's 85 GPU-hours); the development fold alone is 16.13.
- **Budget statistics of the 8 timing fits:** loss still falling over the last 100 steps in 7 of 8; lowest at step
  1,000 in 6 of 8.
- **Guide v1.12:** §8 (models table; "Deep models (D49)"), §15, §18 (two limitation rows; compute row).
- **Not done:** no deep-model grid run; no Colab loop; no test fold run. Waiting for the author.

## 2026-12-08 — D49 amended (20 configurations, 37.51 GPU-hours accepted); D50: Colab loop for the deep development fold prepared

- **Author's decisions:** keep 20 configurations for both deep models; accept 37.51 GPU-hours (the 35 GPU-hour
  threshold was a rough limit); prepare the Colab resumable loop for the development fold. Asked one question
  (stopping); the author chose: every fit runs 1,000 steps and predicts with the weights of its best validation check
  (D50).
- **Built:** `tools/nb4_deep_dev_bundle.py` (12 input files, 61.8 MB; the input hash of every file equals the 6 CPU
  units' of its variable, level and version), `tools/make_nb4_deep_dev.py` → `notebooks/NB4_deep_dev.ipynb` (18
  groups, 540 units, resumable, `STOP_AFTER_H` = 5.5), `tools/nb4_deep_dev_pull.py` (checks, status, notebook without
  Colab user metadata), `src/deep.py` (`dev_configs`, `best_weights_callback`, `clean_colab_notebook`;
  `budget_stats` skips the step-0 sanity check; `timing_budget.csv` unchanged after that change).
- **Checks:** `tests/test_deep_dev.py` and `tests/test_deep_lowmem.py` in the neuralforecast environment: 11 OK
  (every one of the 40 configuration × horizon fits ran 2 steps with finite predictions; best weights: N-HiTS best at
  the last check, PatchTST best at step 2, both as the test expects). Main suite 77 OK (7 skipped). Smoke run of the
  notebook as a script: 12 units; rerun skipped 12; `STOP_AFTER_H = 0` started none; a removed unit reran with the
  same score (1.2153); `nb4_deep_dev_pull.py --smoke` read them back. The timing notebook cleaned by the shared
  `clean_colab_notebook` is byte-identical to the committed one.
- **Drive:** the bundle, `deep.py`, the notebook and the manifest synced to `G:\My Drive\heew-nb4-deep-dev\` (17
  files, hashes checked on copy).
- **Not done:** the loop itself (the author runs it); no test fold.

## 2026-12-08 — Deep development fold: session 1 pulled (126 of 540); Colab GPU usage limit reached

- **Run (author):** session 1 on a Colab T4 (free tier), 07:41–10:35 UTC by the units' finish times; Colab then
  refused GPU time ("usage limits"). No unit was lost: each unit is written atomically; the one running at the cut is
  redone next session. The summary cell did not run (no `summary.json`).
- **Pulled** (`tools/nb4_deep_dev_pull.py`; all checks passed: bundle hashes, GPU, no test year, 40 refit predictions):
  126 units, 2.92 GPU-hours; N-HiTS day-ahead E V0–V2 and C V0 complete, C V1 6 of 30 (results_summary, "N-HiTS and
  PatchTST timing check", progress paragraph). The Drive notebook had no executed copy saved; the pulled notebook
  equals the committed one.
- **Pull tool:** now also writes the pace against the D49 projection (status.csv `projected_h`; status.json
  `pace_vs_projection`, `remaining_h_at_pace`): 1.34 ×, 18.71 GPU-hours left at that pace (the projection said 16.13
  in all). Cause, as far as measured: the timing configuration is faster than the drawn configurations. Smoke pull
  rerun OK.
- **Open (author):** how to get the remaining GPU time (wait for the free-tier reset, paid Colab compute, or another
  platform). No test fold.

## 2026-12-10 — Deep development fold: session 2 pulled (229 of 540)

- **Run (author):** session 2 on a Colab T4 (free tier), 07:57–10:48 UTC by the units' finish times, again ended by
  Colab's GPU usage limit. Drive for desktop had not synced the new files; the author downloaded `out/` as a zip.
- **Pull tool:** `--zip` (extracts to `data/interim/nb4_deep_dev/from_zip/`, accepts only `out/units/*.json` and
  `*.npz`, then the usual checks); status.json `software` (units per distinct software record). Checks passed (bundle
  hashes, GPU, no test year, 70 refit predictions); the 126 session-1 unit files in the zip are byte-identical to the
  committed ones (git shows no change). Smoke pull rerun OK.
- **Progress (results_summary, progress paragraph):** 103 new units, 2.88 GPU-hours; 229 of 540, 5.79 GPU-hours;
  N-HiTS day-ahead complete; N-HiTS h = 1 E V0 complete, E V1 19 of 20 configurations. Pace 1.22 × the projection;
  13.88 GPU-hours left at that pace.
- **Software:** Colab's image moved from Python 3.13.16 to 3.13.18 between the sessions; every other recorded version
  is the same. Recorded per unit; noted in results_summary.
- **Not done:** the rest of the loop (author); no test fold.

## 2026-12-12 — Deep development fold complete (540 of 540); joined into the development-fold report; F38

- **Run (author):** sessions 3–5 on Colab Pro after session 2 (T4 in every unit); 540 of 540 units, 15.82 GPU-hours
  in 5 sessions (results_summary, "NB4 — deep models on the development fold", Sessions). The author downloaded
  `out/` as a zip and the executed notebook.
- **Pull:** `tools/nb4_deep_dev_pull.py --zip ... --notebook ...` (the zip check now accepts `out/summary.json`); all
  checks passed; the notebook is committed without Colab's user metadata (no name, user id or e-mail in it; checked
  by grep).
- **Report:** `tools/nb4_dev_report.py` joins the 180 deep refit predictions (D49 item 4): same sets, scopes, rows and
  statistics; `budget_capped` column; new `lowest_median.csv` and `deep_budget.csv`; deep selection rows in
  `selected.csv`; tables.md labels the deep rows "(budget-capped)". Checks all true, among them the two new ones (deep
  refits have the CPU units' series; deep rows have LightGBM's series and cells). The CPU rows of scores, scores_seed,
  per_series, selected, series_left_out and runtime are identical to the previous version (compared frame by frame).
- **Finding F38** (and an update bullet on F36): LightGBM lowest in 21 of 24 building E^meas rows (and E^all); N-HiTS
  lowest in Cooling h = 1 buildings (a tie at seed precision) and in every V0V2 aggregate h = 1 row; 374 of 540 deep
  fits still improving at 1,000 steps. PatchTST selected configuration 0 in all 6 groups.
- **Correction (reply to the author):** I said PatchTST's configuration 0 was the only drawn configuration with a
  1,024 window batch; 7 others have it (`deep.dev_configs`). Not used in any doc.
- **Not done:** no test fold for any model (D08); the open points of F38 wait for the author.


## 2026-12-12 — Decisions on F36 and F38 before the test folds: D51–D55 (in progress)

- **Author's decisions (6 items):** recorded as D51 (seasonal naives and LightGBM frozen; their test folds run once),
  D52 (Ridge α grid 1e-5 … 1e5), D53 (version effect = training + input effect; swapped inputs), D54 ("lowest" and
  "tied"), D55 (deep budget check, N-HiTS at 3,000 steps); item 6 as a clarification under D50 (configuration 0 is in
  every search; it is not exactly the library default: checked against the installed libraries, details in D50).
  Guide v1.14 (§7, §12).
- **D51 run:** `tools/nb4_fold_run.py` (new): per unit the development fold first through the same code, which must
  equal the saved development predictions exactly (gate; checked on the 24 Heat and PV aggregate units before the
  launch), then 2018–2022; boosters saved (gzip model text, mtime 0) and the feature pipeline in the run JSON. A first
  launch stopped at the first booster save (`gzip.open` takes no `mtime`; fixed with `gzip.GzipFile`); the naive JSONs
  written before the fix carry the earlier tool hash. Chain started 2026-12-12 (`data/interim/nb4_folds/chain.sh`):
  naives + LightGBM V0–V2, then the LightGBM V3 development fold, then LightGBM V3 folds. Progress below.
- **D52:** Ridge development fold rerun with the new grid started (48 units; the LightGBM and naive units kept).
  `src/nb4_models.py` (Ridge fit/predict, equal to `forecast.ridge_path`); Ridge models saved for D53.
- **D55:** `tools/make_nb4_deep_budget.py` → `notebooks/NB4_deep_budget.ipynb` and `tools/nb4_deep_budget_pull.py`;
  smoke run on CPU OK; the pull tool's scoring of the 1,000-step arm equals the development report's medians (36 rows,
  to 1e-12). Notebook synced to Drive (`heew-nb4-deep-dev/NB4_deep_budget.ipynb`; the bundle there matches the
  manifest). Projection 2.8 T4 GPU-hours. Waiting for the author's run.
- **Scoring code:** `src/nb4_scoring.py` (new): the scoring of `tools/nb4_dev_report.py` moved unchanged, with the
  evaluation year as a parameter (for the test folds).
- **D53 tool:** `tools/nb4_version_effect.py` (swapped inputs through the saved pipeline of A; S(A, A) must equal the
  saved prediction exactly). Naives on the development fold: 96 of 96 own-input predictions reproduced; the training
  effect is exactly 0 in all 96 naive decomposition rows (V0 inputs never need the fallback, so S(V1, V0) = S(V0, V0)):
  the naives' version effect is all input effect, as the author expected. Ridge and LightGBM wait for their saved
  models (Ridge rerun, fold-runner dev boosters). Deep models deferred (D53 f).
- **D52 result:** Ridge rerun finished (48 units, 4,115 s, alongside the fold run). Report regenerated after a refactor
  check (old and new report code on the same inputs: 8 tables identical). 8 of 48 Ridge selections at an edge, all at
  α = 1e-5 where the search score is flat (< 5e-9 relative to the next value); none at the upper edge; lowest model
  unchanged in all 192 headline rows. Ridge rows of results_summary regenerated (format checked on 34 unchanged rows).
- **D54 result:** `lowest_test.csv`: buildings E^meas/E^all LightGBM "lowest" in 21 of 24 rows each, Cooling h = 1
  "tied" (Holm-adjusted p 0.43–0.92); E^rep buildings all "tied"; aggregates "not tested". F39; update notes on F36, F38.
- **D53 result (naives, Ridge):** `tools/nb4_version_effect.py` (870 s): 180 of 180 own-input reproductions exact;
  312 decomposition rows; LightGBM 12 units pending (boosters from the D51 dev phase). F40 (provisional, to be completed
  with LightGBM).

## 2026-12-12 (later) — D56 (symmetric decomposition; deep decomposition on the test folds only); the D51 run relaunched

- **D51 run interrupted:** a restart of the agent session killed the chain (it ran as an agent background task) at
  LightGBM Electricity buildings h = 1 V1, seed 2, in the development fold; no test year touched; seeds 0–1 of that
  unit saved. Relaunched at 11:12 local time as a process of its own (WMI, `data/interim/nb4_folds/launch.ps1`, keeps
  the PC awake); Python and package paths set in `chain.sh` (environment checked in a WMI-started test). It resumed at
  seed 2. Reference copies of both scripts in `tools/` (local paths replaced by placeholders).
- **D56 (author):** headline training and input effects = averages of the two orders (sum exactly to the total); the
  one-order versions and the interaction are kept. Deep models: no development-fold refit; decomposition on the test
  folds from weights the (future) deep test-fold notebook saves. Storage estimate measured on the development selections:
  about 11.1 GB for 900 units (N-HiTS 14.7–19.2 MB, PatchTST 2.2 MB per unit). Guide v1.15 (§7, §12).
- **Tool:** `tools/nb4_version_effect.py` writes the symmetric columns and stops if training + input differs from the
  total by ≥ 1e-12; outputs merged per unit; `reproduction.csv`, `naive_fallback.csv` new.
- **D56 rerun (development fold):** 180 of 180 reproductions; max |training + input − total| 1.4e-17. Naives: training
  with V1 inputs non-zero in 18 V1 aggregate rows (fallback mean on gapped V1 aggregate inputs; symmetric ≤ 0.008), so
  "input effect only" holds exactly for buildings and V2 only. Ridge E^rep: symmetric input 78–97 % of the total.
  F40 and results_summary rewritten.

## 2026-12-12 (later) — Ridge grid answer (author's item 1); a correction to the D52 summary; D51 progress script

- **Ridge, D52 grid (development fold):** 8 of 48 selections at an edge, all at the lower edge α = 1e-5 (flat score),
  none at the upper edge. Selected α changed in 39 of 48 units, by more than 0.01 in 30. Ridge headline medians changed by
  more than 0.01 in 22 of 192 scored rows (17 aggregate rows, mostly Heat day-ahead, at most 0.086; 5 building E^rep
  rows, ≤ 0.6 % relative); building E^meas/E^all at most 0.0075.
- **Correction:** results_summary said the selected α changed in 44 of 48 units. In 5 of them (α ≈ 6.158) both grids
  contain the same value and the floats differ only in the 15th significant digit (exact float comparison); the right
  count is 39. Corrected in results_summary; F39 extended with the counts above.
- **D51 progress:** `tools/nb4_folds_progress.py` (reads only) counts finished units and estimates the time left from
  the development refit times scaled by training years (calibrated on finished test folds once there are any). At
  writing: 69 of 688 units (naives 48/288, LightGBM V0–V2 21/288, LightGBM V3 0/112 incl. its search); about 125 h
  left (an estimate; fold-run fit times are 0.86–1.95 × the development refit times). LightGBM in the F40
  decomposition waits for the remaining 27 development-fold units (about 6 h).

## 2026-12-12 (later) — D57: Ridge frozen; Ridge test folds queued in the D51 run

- **D57 (author):** NB4 test design frozen for Ridge (D52 grid, selections of the rerun development fold, per-series
  models, universe per fold; the 8 lower-edge selections stay). Ridge test folds 2018–2022 run once for V0–V2, every
  model and its pipeline saved.
- **Choice (the agent's): queued in the same run.** 4 cores / 8 logical processors, all busy with LightGBM's 8
  threads; a parallel process could not be kept under about 5 % slowdown.
- **Code:** `run_ridge` in `tools/nb4_fold_run.py` (development arithmetic; all 20 α from one SVD, selected column;
  models in `data/interim/nb4_folds/models/ridge_*.npz`). Checks before the relaunch: the new code skips all finished
  naive and LightGBM units (settings hashes unchanged); Ridge development fold reproduced exactly on the 24 aggregate
  units and Heat buildings h = 1 V0 (65 s, as the development run's 66 s). A first test stopped on a duplicate key in the
  run file (the prediction had already matched); fixed.
- **Relaunch:** the chain's Python was stopped right after `lgbm_E_building_da_V2_dev` finished (13:07 local; the next,
  5-series aggregate unit had just started and is redone, seconds); relaunched 13:08 through WMI with step 1 = naive,
  Ridge, LightGBM V0–V2 (`chain.sh`; reference copy `tools/nb4_folds_chain.sh`; time stamps now local without "Z").
  `tools/nb4_folds_progress.py` counts Ridge: 95 of 976 units at 13:10; about 127 h left (an estimate).

## 2026-12-12 (later) — D58: compute cut before any test score (folds A, B; V3 control light; LightGBM seeds 0–1)

- **Stop (item 0):** run stopped 13:30:08 right after `ridge_C_building_da_V0_dev`, still in the development fold.
  No NB4 test-year prediction, model, run file or score existed (all files `_dev`; a search of `data/interim/` and
  `results/` for 2018–2022 fold files found none; the run log has fit times and rounds only). Nothing deleted.
- **Code:** `tools/nb4_fold_run.py` folds dev, A, B and `--seeds` (development settings unchanged; a development unit
  done with more seeds is kept); `tools/nb4_universe.py` folds A, B (A = yearly 2018, B = yearly 2020, identical;
  old rows unchanged); `tools/nb4_dev_run.py --config-from V1 --seeds 0 --levels` (V3 control; tested on PV
  aggregates, configuration 7 = V1's); `tools/nb4_deep_projection.py` plans d58; `tools/nb4_folds_progress.py`
  rewritten (D58 counts, CPU projection per family, `--alone`); `tools/nb4_version_effect.py` LightGBM seeds 0–1.
- **Interim:** the Ridge development fold ran alone 13:30–14:01 (`--folds dev`): 48 of 48 Ridge units reproduced.
- **Two test commands of mine started real work:** a skip test that included unfinished Heat-building units ran
  LightGBM development units (seed 0 of Heat buildings h = 1 V0; stopped), and the second command of that test (seeds
  0–1) kept running in the background, 13:44–14:02, alongside the Ridge run, until its output pipe (`head`) closed: it
  finished Heat buildings V0 h = 1 and day-ahead (seeds 0–1) and seed 0 of h = 1 V1. All exact development
  reproductions, valid under D58, kept. The two runs slowed each other (Heat-building fit ratios 1.8–2.3).
- **Projection and seeds:** seeds 0–2: 43.2–57.0 CPU-h → seeds 0–1: 31.3–40.9 (LightGBM V0–V2 23.3–31.7, Ridge 3.3,
  V3 control 4.7–5.9). Deep test folds 8.91 GPU-h (16.56 with N-HiTS at 3,000 steps).
- **Relaunch:** 14:02:34 local (WMI), chain: V0–V2 naive/Ridge/LightGBM (seeds 0–1) dev → A → B; V3 control refits;
  V3 dev → A → B. At relaunch: 122 of 496 units (naives 48/144, Ridge 48/144, LightGBM V0–V2 24/144, V3 control
  2/64). The LightGBM decomposition (F40) waits for the end of the development fold ("== fold A").
- Guide v1.16 (§8, §17, D07 summary); D07 marked superseded for the test folds; D58 written.

## 2026-12-12 (later) — D58 item 2 confirmed

- The author confirmed the agent's reading of D58 item 2 (V3: one development refit with V1's selected configuration,
  early-stopped on V3's own 2017 targets; its round count used in A and B); recorded in D58. Next: the run continues;
  LightGBM joins F40 when its development fold ends; the D55 budget-check pull waits for the author's Colab run, and no
  deep test-fold run is prepared until the author decides the step count.

## 2026-12-12 (later) — D58 run: development fold finished; keep-awake replaced; LightGBM version effect started

- **Development fold finished** at 9,691 s after the relaunch (about 16:44 local); fold A started (naives first). All
  LightGBM V0–V2 development units reproduced the saved development predictions (the run stops otherwise).
- **Launcher gone:** at 16:44 the launcher process (PowerShell 14452, which keeps the PC awake) was no longer running,
  while its chain (bash 17552, Python 18872) ran on; when and why it ended is not known (no line in `launch.log`).
  Replaced by `data/interim/nb4_folds/keepawake.ps1 -Target 17552` (WMI, PID 4348; keeps the PC awake while bash 17552
  runs; reference copy `tools/nb4_folds_keepawake.ps1`).
- **LightGBM version effect (D53/D56, development fold, seeds 0–1):** started 16:45 as a process of its own (WMI,
  below-normal priority so the fold run keeps the CPU first; 4 threads), one variable per call (PV, H, C, E; outputs
  merged per call): `data/interim/nb4_version_effect/ve_chain.sh`, log `data/interim/nb4_version_effect/run.log`.
- Progress at 16:46 (`tools/nb4_folds_progress.py --seeds 0,1`): 194 of 496 units; about 27 CPU-h projected.

## 2026-12-12 (later) — D55 budget check pulled (F41)

- The author ran `NB4_deep_budget.ipynb` on a Colab T4 and downloaded `out_budget` and the executed notebook (Drive for
  desktop had not synced `out_budget/`). Pulled with `tools/nb4_deep_budget_pull.py --zip … --notebook …` (zip names
  checked: 36 unit files and `summary.json`). Checks: 18 of 18 fits, Tesla T4, bundle and deep.py hashes, the loop's
  configurations, 3,000 steps; 1,000-step medians = `dev/scores_seed.csv` (36 rows, ≤ 5.6e-17). Notebook metadata as
  the development notebook's (no user fields).
- Result (F41, results_summary "NB4 — D55 deep budget check"): medians −4 to −10 %; Cooling day-ahead V1 − V0 and
  V2 − V0 gaps shrink by 22–37 % and stay positive; Electricity h = 1 gaps within ±0.006; N-HiTS below LightGBM for
  Electricity h = 1 at 3,000 steps (above it at 1,000); 10 of 18 fits still improving; 0.94 → 2.82 GPU-h.
- Waiting for the author's step-count decision before any deep test-fold notebook. F38 has an update note.
