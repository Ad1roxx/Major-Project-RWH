# 09: Open items

## TODO, FIXME and XXX comments in the code

None.
- **Command:** `grep -rn -E "TODO|FIXME|XXX|HACK" --include=*.py --include=*.js .`,
  excluding `venv/`.
- **Result:** no matches in any tracked `.py` or `.js` file.
- **The backlog lives elsewhere:** in `TODO.md`, not in code comments.

## Features started but not finished

| Item | State | Source |
|---|---|---|
| Validation against verified RWH structures | `validation.py` (ROC-AUC harness) is written but has no input. `data/rwh_structures.geojson` doesn't exist, so it reports `missing_data`. The agreement test with MGNREGA works (`tools/validate_mgnrega.py`) was run instead | `TODO.md` A1b; coverage 0% in 07 |
| Learned (ML) model, Sprint 4 | Planned; nothing built. scikit-learn isn't installed | `TODO.md` C2 S4.1–S4.6; `README.md` Roadmap |
| Automated PDF report (ReportLab) | Planned; not started | `TODO.md` S4.7 |
| `setup_data.py` | Exists but is marked unverified | internal notes |
| Buffered re-export of rivers and population | Deferred since 4 Aug 2026 (edge effects at the district border) | `TODO.md` A1; paper §5.13 |
| Finer input layers (land cover, elevation, population, flow-accumulation drainage) | Listed only | `TODO.md` C3; paper §5.14 |
| Real cost scenario (land value, protected areas, construction cost) | Not started; "Low-earthwork" is a proxy | `TODO.md` D4; paper §4.5 |
| Storage-oriented variant (soil order reversed) and aquifer layers | Future work | paper §5.11, §5.14 |
| PROMETHEE and VIKOR aggregation | Not implemented | paper §2.3, §5.14 |
| Monthly SCS-CN runoff mode | Not started (needs monthly CHIRPS) | `TODO.md` D5 |
| Streamlit deprecations (`use_container_width`, `st.components.v1.html`) | Still used; warnings printed on every run; Streamlit pinned `<1.62` | `TODO.md` D5; `requirements.txt` |
| Classified GeoTIFF | `exports.classified_geotiff` exists and is written by `python exports.py`, but isn't offered in the app | `exports.py:137`; `views/method.py` |
| Percentile classification mode | Implemented (`CLASSIFICATION_MODE = "percentile"`) but switched off | `criteria.py:316`; `gis_analysis.py:380-382` |
| Quantile rainfall scoring | `score_quantiles` and its constants kept "for reference"; not used in the pipeline | `criteria.py:219-220, 360` |

## Where the repo contradicts the paper (`RWH_PAPER_FINAL (2).pdf`)

Listed only. None of these have been fixed.

| # | Where | Repo says | Paper says | Note |
|---|---|---|---|---|
| 1 | App sidebar, dialog and Method page | CR **0.0236** | CR **0.0235** | The app builds the scoring matrix from the editor table rounded to 3 dp (`utils/ui.matrix_table`); `CHANGELOG.md` 2026-11-02 phase 1 records this as deliberate |
| 2 | Map legend in the app | "Consistency Ratio: 0.024" | 0.0235 | Rounded display of the same 3-dp matrix |
| 3 | `README.md` "Current result" | High **18.5%** (2,107 km²), Medium 54.8%, Low 26.7%; "A full run takes about 1.6 s" | High **6.44%** (735.0 km²), Medium 52.48%, Low 41.08% | README predates the 2 Oct soil-legend fix. Measured run time is now 1.1–1.3 s (04) |
| 4 | `README.md` class labels | "High (≥ 0.85)", "Low (< 0.65)" | Low ≤ 0.65 < Medium ≤ 0.85 < High | Code uses the paper's convention (`gis_analysis.py:387-389`) |
| 5 | `README.md` Roadmap | "±20% retains 90% of the top-10"; "4 weightings"; AUC validation unchecked ("blocked") | 87.5% mean retention; 5 scenarios; agreement test done (AUC 0.661) | README not updated |
| 6 | `README.md` criteria table | Rainfall 1,184–1,713 mm | 1,189–1,714 mm on the analysis grid | README quotes the source raster range; the paper quotes grid values |
| 9 | `docs/AHP_MATRIX_AUDIT.md` | High share "18.51%"; random-matrix mean "18.75% ± 2.24" | 6.44%; mean 6.51% (SD 1.56, range 3.24–10.85) | The audit document predates the soil fix; the paper's figures come from the re-run |
| 10 | `TODO.md` | A0 "Paper — parked until validation is done"; A1b "CURRENT FOCUS"; E "`git init`" unchecked; D5 "Fixed mm rainfall bands" unchecked | Paper complete; git in use since 3 Oct; fixed-band comparison reported (Table 12) | Backlog not updated |
| 11 | Wording "17–49%" | Now "17–50%" in `views/agreement.py` and `utils/structures.py` docstring (changed 2 Nov 2026) | "17–50%" (16.7% strict to 50.0% lenient) | No remaining mismatch in code. "17–49" survives only in historical records (`CHANGELOG.md:21`, `docs/UI_OVERHAUL_PLAN.md`) |
| 12 | `tools/validate_mgnrega.py:530` | Block name "Sawali" (Census taluka spelling) | "Saoli" | Same block, different spelling; the printed text in the script uses "Saoli" |
| 13 | Project name | Folder `rwh_gis_assistant`, README "RWH Site Suitability Planner" | Paper title "Reproducible GIS-Based Multi-Criteria Decision Analysis…" | `TODO.md` E notes the folder name is left over from the dropped NLP framing |

**Checked and consistent with the paper:**
- **Thresholds:** 0.65 / 0.85.
- **Coverage gate:** 0.80.
- **Ramp and lookup anchors** for every criterion (paper Table 4 vs `criteria.py`).
- **Soil scores:** Loam 1.00, Sandy Clay Loam 0.80, Clay Loam 0.60, Clay 0.25.
- **Settlement curve:** 0 → 0.05, 1 → 0.97, 3 → 1.00, 5 → 0.97, 15 → 0.10.
- **Rainfall floor:** 0.20.
- **AHP matrix and weights:** paper Eq. 3 vs `ahp.py:86-93`.
- **RI:** 1.24.
- **Drainage window:** 2.5 km.
- **Separation:** 5 km.
- **Sites:** 25.
- **Settlement threshold:** 400 persons/km².
- **CHIRPS cut-off:** ≤ −100.
- **Validation settings:** seed 42, 10,000 background cells, 2,000 bootstraps.
