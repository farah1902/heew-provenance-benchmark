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
