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
