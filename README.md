# heew-provenance-benchmark

How much does a dataset's own cleaning change building-load forecasting results? This repository measures it on
HEEW (Dong et al., *Scientific Data* 12:1727, 2025), which releases raw files, cleaned files and the cleaning code.
The code reproduces the cleaned files exactly, so every curated cell can be located. The effect is then tested on a
second dataset (BDG2).

Status: phase P3 (repository set-up). Plan: `docs/research_guide.md`. Decisions and findings: `docs/decisions.md`,
`docs/findings.md`. Numbers: `docs/results_summary.md`.

## How to run
See `CLAUDE.md` ("How to run"). The data are not in this repository: `tools/get_data.py` fetches the HEEW archive
from figshare (or copies a local copy), checks its SHA-256 and extracts it into `data/raw/`.

## Licences
Code: MIT (to be added at release). HEEW data: CC BY 4.0 (Dong et al., figshare doi:10.6084/m9.figshare.28425647);
the HEEW cleaning code is MIT. The raw HEEW files are not redistributed here. Details: `docs/licences.md`.
