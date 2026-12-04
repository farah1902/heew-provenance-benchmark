# HEEW: go / no-go verdict (based on HEEW_audit.md, 2026-12-02)

## Verdict: conditional GO
Build on the **raw** HEEW files with our own documented cleaning. Do **not** use the published cleaned files as they are.

Why the raw files make this possible:
- The raw data is in the figshare archive.
- The authors' code reproduces the published cleaned files exactly.
- The time axis is clean (78,888 hours, Arizona local standard time, no DST issues).
- We know the exact position of every value the authors filled in.

## Status by variable
| Variable | Status | Key facts |
|---|---|---|
| Electricity | Green, with masking | 146 buildings; only 0.68% of region electricity is filled in; COVID drop visible (-10% Mar-Dec 2020). Mask the ≥24 h zero runs (284,760 h; BN110-113 at 0 for about 2.7 years). The sum of buildings vs the measured campus total drifts from 88% in 2014 to 112% in 2022. |
| Cooling | Amber, rebuild from raw | 142,974 real readings in 17 buildings were wrongly set to "not installed" (the Q75 = 0 bug); 44,087 peaks were overwritten. The sum of buildings is 164% of the measured CN01 total and 160% of CN04. |
| Heat | Amber/Red | Only 45 buildings; measured heat exists only for CN03; 151,738 real readings were deleted. Usable at CN03/region level only. |
| PV | Amber | 46 buildings, fine at building level. The "region" PV covers only 38% of the measured campus PV; CN04 PV is junk (36.7% filled in). There is no irradiance data, so an external source is needed. |
| Emissions | Red as a forecasting target | Calculated exactly from (Total Energy - own PV) × a fixed factor, so it adds no information beyond energy. The source's own emission series was replaced. |
| Weather | Green, after small fixes | Single station (KPHX via Weather Underground). The pressure is station pressure, not sea level. 15 hours have T = 0 °F. No solar radiation. |
| Hierarchy | Green, with caveat | Exact by construction, which is good for reconciliation methods. It must be described as a metered-building hierarchy, not the actual campus totals. |

## Our cleaning rules
1. Start from the raw files.
2. Keep separate codes for "not installed", "missing" and "measured zero".
3. Mask suspicious values instead of filling them in. Keep raw peaks unless they are physically impossible.
4. Flag zero runs of 24 h or more.
5. Fix impossible weather values.
6. Release the code and the masks.

## Next steps
1. Choose the research direction.
2. Finalise the building and variable scope.
3. Build the cleaned version.
4. Choose a second dataset for external validation.
