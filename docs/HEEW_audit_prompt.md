# Task: Full data-quality audit of the HEEW dataset

You are auditing the **HEEW dataset** (Dong et al., *Scientific Data* 12:1727, 2025, DOI 10.1038/s41597-025-06010-8; data at figshare DOI 10.6084/m9.figshare.28425647; code at https://github.com/hanjiang98/HEEW-dataset). The goal is to decide whether it is solid enough to build a Q1 journal paper on. Your output is **one markdown report, `HEEW_audit.md`**, that a reviewer who cannot see the data can read and trust.

## Ground rules
- **Never modify the original files.** Work on copies or in memory.
- **Report facts and exact numbers, not opinions.** Every claim in the report must come from code you actually ran. If something could not be checked, say so explicitly and say why.
- Put all scripts in an `audit/` folder so the audit is reproducible, and list them at the end of the report.
- Python + pandas/numpy is fine. Be memory-aware (152 files × ~79k rows each).
- When a check fails or looks odd, show **3–5 concrete example rows** (file, timestamp, values).
- Do not "fix" anything. Only detect, count and describe.

## What the paper claims (verify each one, report CONFIRMED / CONTRADICTED / CANNOT VERIFY with evidence)
1. 152 files: `Total_energy.csv`, `Total_weather.csv`, `CN01_energy.csv`–`CN04_energy.csv`, `BN001_energy.csv`–`BN147_energy.csv` (note: these names add up to 153 — find out which is true).
2. Hourly data from 2014-01-01 00:00 to 2022-12-31 23:00 → 78,888 hours expected.
3. 11,987,328 records in total (find out what this number counts: rows? rows × variables? reconcile it).
4. Hierarchy: CN01 = BN001–BN011, CN02 = BN012–BN036, CN03 = BN037–BN136, CN04 = BN137–BN147; each community = element-wise hourly sum of its buildings; region (Total) = sum of the 4 communities.
5. Missing rate = 0% and abnormal rate = 0% for every file after cleaning.
6. Placeholder for "equipment not installed": the paper says **−1** in one place and **0** in another. Find out which is actually used (or both, or something else).
7. Availability shares across buildings: electricity 99.3%, PV 29.9%, cooling 66.0%, heat 37.4%, total energy 99.3%.
8. BN075 has PV only, no loads.
9. Late-starting buildings: BN001 (2016), BN018 (2018), BN043 (2018), BN048 (2015), BN053 (2015), BN068 (2019), BN122–BN124 (2017), BN142 (2017).
10. Total energy [mmBTU] = Electricity[kW]·3412/1e6 + Cooling[Ton]·3.51685·3412/1e6 + Heat[mmBTU].
11. Weather variables: temperature, dew point, humidity, wind speed, wind gust, sea-level pressure, precipitation. The paper also mentions "solar radiation" in `Total_weather.csv` — check whether it exists. Check whether weather exists only at region level or also per community.
12. Emissions are estimated, not measured: net = emissions from energy use (2009 eGRID factors, GWP 21 for CH₄ and 310 for N₂O) minus a PV offset shared across buildings in proportion to their consumption.
13. The raw (uncleaned) data is also released for comparison. Check the figshare files **and** the GitHub repo for any raw/uncleaned version.

## Audit sections (the report must follow this structure)

### 1. Inventory
- List every file: name, size, number of rows, number of columns, column names (exact header strings), dtypes.
- Are the column names and order identical across all energy files? List any differences.
- Contents of the GitHub repo: what scripts exist, whether raw data is included, and whether the cleaning parameters (μ=5, k=3 clusters, ε=3000, seed=77) match the paper.

### 2. Time index
- How the timestamp is stored (Year/Month/Day/Hour/Weekday columns? a datetime column?). Hour range: 0–23 or 1–24?
- Per file: first and last timestamp, row count vs 78,888, duplicate timestamps, missing hours (list the gaps).
- Does the Weekday column match the actual date? Count mismatches.
- **Time zone:** Arizona does not observe daylight saving time. Check for DST artefacts (a duplicated or missing hour in March/November). Find the hour of peak average PV output at region level. Solar noon in Phoenix is around 12:00–13:00 local time; a peak around 19:00–20:00 would suggest UTC. Report the PV daily profile (mean by hour, 24 values) and do the same for temperature (expect a minimum around dawn and a maximum around 15:00–16:00 local time).
- Are energy and weather timestamps aligned row by row?

### 3. Missing values and placeholder coding
For every file × variable, count: NaN, empty strings, exactly −1, exactly 0, other negative values, and non-numeric strings.
- Is the "not installed" period encoded as −1, 0, NaN, or something else? Show examples at the start of a late-starting building (e.g. BN018 in 2014–2017).
- **Flatlines:** runs of the same value lasting ≥ 24 consecutive hours (excluding placeholder periods). Report per variable: number of runs, longest run, and the share of hours affected.
- **Zero runs** inside active periods (e.g. electricity = 0 for days in a building that is otherwise active).
- Build a **per-building availability table** (one row per file): for each variable, the first and last active timestamps and the % of active hours that are non-placeholder. Compare it with claims 7, 8 and 9.

### 4. Physical plausibility
Report counts and examples for:
- Negative electricity, cooling, heat or PV values (outside the placeholder code).
- PV > 0 at night (local hours 20:00–05:00, after fixing the time zone), and PV at night as a share of total PV energy.
- Total energy < 0. Emissions < 0 (net-negative is possible for PV-heavy buildings; report how often and where).
- Seasonality at region level: monthly means of electricity, cooling, heat and PV. Cooling should peak in summer and heat in winter.
- Weather ranges: temperature (Phoenix: roughly 20–122 °F), humidity in 0–100, dew point ≤ temperature, wind gust ≥ wind speed, pressure roughly 29–31 inHg, precipitation ≥ 0. Count every violation.
- Extreme spikes: values above the 99.99th percentile, or above 5× the upper quartile per variable. Show the top 10 per variable at region level.

### 5. Imputation fingerprints (most important section)
About 796k energy, 12.6k PV, 50k GHG and 8.4k weather points were filled in by the authors. We need to know **where the filled-in values are** so that results can be reported with and without them.
- If a raw/uncleaned version exists (from figshare or GitHub), diff it against the cleaned files and build an exact mask of the changed or filled points. Report per variable, per file and per year.
- If there is no raw version, estimate the mask using the paper's method:
  - a value equals (within 1e-6) the mean of its t−1 and t+1 neighbours; or the mean of t−24 and t+24; or t−168 and t+168; or t−720 and t+720 (one month);
  - straight-line (linear) segments of 3 or more points;
  - isolated values that break the daily pattern.
- Report the estimated share of filled-in points per variable and per year at region level, plus the 10 buildings with the highest share. Check whether the filled-in points cluster in time (e.g. particular months or years).
- Try running the authors' GitHub code on raw data, if available, and check whether it reproduces the published files.

### 6. Hierarchy consistency
For each variable (electricity, cooling, heat, PV, total energy, emissions) and every hour:
- CN0k − sum(its buildings), and Total − sum(CN01..CN04), and Total − sum(all BN).
- Report the max absolute difference, the mean absolute difference, the share of hours with |difference| > 1e-6, and relative errors.
- **Specifically test whether −1 placeholders were included in the sums.** If they were, community totals would be offset by −(number of non-installed buildings). Compute the sums both with and without placeholders and say which one matches.
- Confirm the building-to-community mapping in claim 4 by finding the assignment that minimises the error.

### 7. Derived variables
- Recompute total energy with the claim-10 formula, and report the residual statistics per file.
- Emissions: report the correlation of emissions with total energy and with PV per building. Try to reproduce the region-level emissions with the claim-12 factors (MWh conversion, lbs to metric tons using 2204.62) and report how close you get. Report the ratio of emissions to total energy over time: is it constant, or does it change?

### 8. Weather file
- Columns, units, gaps, and duplicates. Does solar radiation exist?
- Monthly climatology (temperature, humidity, precipitation) for a quick sanity check against Phoenix.
- Correlation of hourly region electricity and cooling with temperature (Pearson, plus binned means by 5 °F).

### 9. Statistical profile and real-world signals
At region level and for each community:
- Per variable: mean, std, min, p1, p50, p99, max, and annual totals for each year 2014–2022.
- Visible structural breaks: an annual-level jump of more than 20% from one year to the next. Is the **COVID-19 period (March 2020 onwards)** visible as a drop in electricity? (This is a real signal that should exist; its absence would be suspicious.)
- Autocorrelation of region electricity, PV and emissions at lags 1, 24, 168 and 8760.

### 10. Summary table (end of report)
A single table with one row per check: **Check | Result | Severity (blocking / major / minor / none) | Evidence (number or example)**.
Then a short list of the top 5 problems and the exact numbers behind them. **No recommendations about the paper; only facts.**

## Output format
- `HEEW_audit.md`: self-contained, all numbers in markdown tables, with no images required to understand it. Keep each table readable: aggregate when 152 rows aren't needed. The full per-building availability table (section 3) is the exception and should be included in full.
- Also save `audit/per_building_summary.csv` (one row per file, all per-file metrics) and `audit/imputation_mask_summary.csv`.
- Optional figures go in `audit/figures/`, but nothing in the report may depend on them.
- At the top of the report, add: dataset version or download date, the figshare file list as downloaded, the environment (Python and pandas versions) and total runtime.
