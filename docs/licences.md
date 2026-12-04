# Licences of the data and code used

Checked 2026-12-04 from the sources themselves (commands in the research log of that date). Re-check before release.

| Item | Version used | Licence | How checked |
|---|---|---|---|
| HEEW data (figshare) | article 28425647 v1, published 2025-11-01; file `HEEW-20250912.zip`, 244,469,660 bytes, MD5 `b3ad8aa2ba8c40d74f001d483963cea9` | **CC BY 4.0** | figshare API `api.figshare.com/v2/articles/28425647`: `license = CC BY, creativecommons.org/licenses/by/4.0/`; size and MD5 equal to our copy (`tools/get_data.py`) |
| HEEW code (github.com/hanjiang98/HEEW-dataset) | commit 3d8575f (2025-09-15) | **MIT**, © 2025 Hanjiang DONG | `LICENSE` file in the clone; GitHub API reports `MIT` |
| BDG2 data and code (github.com/buds-lab/building-data-genome-project-2) | to be pinned in NB6 | `LICENSE` file: **Creative Commons Attribution-ShareAlike** (header "Attribution-ShareAlike 4.0 Unported"; the body is the "Unported" legal code, which refers to "Attribution-ShareAlike 3.0 US" as a compatible licence). GitHub API: `NOASSERTION` | GitHub API (`repos/.../license`, raw `LICENSE`), read 2026-12-04 |
| BDG2 Zenodo release | 10.5281/zenodo.3887306 (v1.0, 2020-06-10; concept 10.5281/zenodo.3887305) | **CC BY 4.0** (Zenodo metadata) | Zenodo API search, record metadata `license = cc-by-4.0` |

## What this allows (for the plan in `docs/research_guide.md` §14)
- **HEEW:** CC BY 4.0 allows sharing and adapting with attribution and an indication of changes. Releasing HEEW-R
  (derived files, masks) under CC BY 4.0 is compatible, with attribution to Dong et al. (2025) and the figshare DOI and
  a statement of the changes. The raw files are still not redistributed (guide §14): we point to figshare and the hash.
- **HEEW code:** MIT allows running and adapting it; any copy we redistribute must keep the copyright and permission
  notice. We do not redistribute it now (it is cloned by `tools/get_data.py`).
- **BDG2:** the two sources state different licences (CC BY-SA on GitHub, CC BY 4.0 on the Zenodo v1.0 record).
  **Open, for the author (before NB6):** which version to pin. Using the Zenodo v1.0 archive (CC BY 4.0) keeps the
  derived-results licence simple; if derived BDG2 files are released from the GitHub copy, ShareAlike would apply to
  them. Raw BDG2 files are not redistributed either way.
- **The HEEW paper PDF** is used locally only (table transcription) and is git-ignored.
