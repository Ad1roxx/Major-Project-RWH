# 04: Requirements (for the SRS)

All facts below come from code on `main`, commit `b7e8afe`, on 18 Nov 2026.

## Functional requirements as implemented

### Sidebar (every page) — `app.py`

| ID | Capability | Implemented in |
|---|---|---|
| F1 | Run the analysis ("Run Suitability Analysis", key `run_analysis`) | `app.py:287`; scoring at `app.py:368-380` → `gis_analysis.build_criteria_stack` + `score_stack` |
| F2 | Choose one of 5 scenarios (key `scenario`); rationale caption and priority table shown | `app.py:293`; presets in `ahp.SCENARIOS`; table by `utils/ui.render_scenario_priorities` |
| F3 | Edit the 6 × 6 pairwise matrix in a dialog with a live CR preview, Apply and Cancel | button `matrix_open` (`app.py:310`); `utils/ui.matrix_dialog` (`utils/ui.py:145-167`); reciprocity in `utils/ui.reciprocal_matrix` |
| F4 | Choose one of 4 algorithms (key `algorithm`): AHP + WLC, AHP + TOPSIS, Fuzzy-AHP + WLC, Fuzzy-AHP + TOPSIS | `app.py:316`; `algorithms.ALGORITHMS`, `weights_for_algorithm` |
| F5 | Show the consistency ratio, green under 0.10 and red at or above it, with live weights | `utils/ui.cr_message` (`utils/ui.py:137`); `ahp.AHPEngine.calculate_weights` |
| F6 | Re-score automatically when weights, scenario or algorithm change | `app.py:368-380` (`weight_key` comparison) |
| F7 | Data-file status: count of the 8 files found, with a link to the full list | `app.py:337-341`; `utils/ui.data_status` |
| F8 | Navigate between 5 pages | `st.navigation` in `app.py:26-32` |

### Map page — `views/map.py`

| ID | Capability | Implemented in |
|---|---|---|
| F9 | Zone statistics: district area, then High, Medium and Low share and km² | `views/map.py:23-41`; `gis_analysis._area_statistics` |
| F10 | Interactive map (rebuilt only when the result, matrix or scenario changes) | `views/map.py:43-85`; `utils/map_renderer.render_map` |
| F11 | Basemaps: Dark grey (Esri), OpenStreetMap | `utils/map_renderer.py` |
| F12 | 11 overlays: Boundary; Rivers / Drainage; High Suitability Zones; Top Candidate Sites; Sites for each of the 4 algorithms; Candidate site with an existing work within 600 m; MGNREGA water works (8,243, unverified); Photo-confirmed structures (12 strict · 30 lenient) | `utils/map_renderer.py`; counts as listed in the layer box (browser test TC07) |
| F13 | Data layer panel: 12 layers plus None (13 options), model-score checkbox, opacity slider, legend, click-to-read values | `utils/data_layers.py`, `utils/data_layers.js` |
| F14 | Site popups with criterion scores and raw values; map-click readout of every layer at that point | `utils/map_renderer.py`; `utils/data_layers.js` |
| F15 | Collapsible panels that remember their state; view and layers restored after changing page | `utils/map_panels.js` |
| F16 | Zoom, scale bar, measure tool, minimap | `utils/map_renderer.py` (Folium plugins) |
| F17 | Marker for a site sent from Candidate sites, with a "Clear marker" button | `views/map.py:77-99`; `map_panels.js` `focusMarker` |

### Candidate sites page — `views/sites.py`

| ID | Capability | Implemented in |
|---|---|---|
| F18 | List the top 10 sites for any scenario × method combination (keys `sites_scenario`, `sites_method`) | `views/sites.py:38-71`; `utils/ui.combination_result` |
| F19 | Site cards: rank, score, criteria count, coordinates, details (criteria satisfied, raw values, farmland context), Bhuvan photo links | `views/sites.py:73-136`; `utils/ui.site_contexts` |
| F20 | "View on map" per site: switches the sidebar to that site's combination and marks the site | `views/sites.py:138-152` |
| F21 | Site A vs Site B comparison: score difference, per-criterion values, weighted contributions, arrows | `views/sites.py:156-281` |

### Robustness page — `views/robustness.py`

| ID | Capability | Implemented in |
|---|---|---|
| F22 | Sensitivity tab: ±10/20/30% slider (`sens_delta`), "Run sensitivity", then 3 tables (one-way, map removal, single-parameter) | `views/robustness.py:23-117`; `sensitivity.one_way_sensitivity`, `map_removal_sensitivity`, `single_parameter_sensitivity` |
| F23 | Consensus tab: axis radio (`consensus_axis`), "Compute consensus", then a table, agreement map, CSV and PNG downloads | `views/robustness.py:120-205`; `consensus.consensus_report`, `consensus_csv`, `agreement_png` |
| F24 | Algorithm comparison tab: "Compare all algorithms", then a comparison table and weights table | `views/robustness.py:207-245`; `algorithms.compare_algorithms` |
| F25 | Each result shows the settings it was computed for, and warns when out of date | `utils/ui.setup_note`; session keys `_sensitivity_for`, `_consensus_for`, `_comparison_for` |

### Agreement and Method pages

| ID | Capability | Implemented in |
|---|---|---|
| F26 | Agreement page: caveat box, three metrics (works in High, district in High, ratio), paper comparison sentence | `views/agreement.py`; `utils/ui.works_enrichment` |
| F27 | Downloads: Sites CSV, Sites GeoJSON, Suitability GeoTIFF, Map PNG | `views/method.py:33-50`; `exports.sites_csv`, `sites_geojson`, `suitability_geotiff`, `map_png` |
| F28 | AHP weights table with CR verdict; criterion scoring rules; scenario and algorithm descriptions; data status for all 8 files; run notes | `views/method.py:53-96` |

### Command-line capabilities (no UI)

- **Commands:** rainfall build, hydrology maps, exports, sensitivity, algorithm
  comparison, consensus, paper numbers, figures, AHP audit, MGNREGA pull and agreement
  test. See `01_repo_overview.md` "Entry points".

## Non-functional facts, measured

- **Machine:** see `02_tech_stack.md`.
- **Timing:** `time.perf_counter()` in fresh Python processes. The OS file cache was
  warm (the data had been read earlier the same day).
- **Memory:** Windows `GetProcessMemoryInfo` peak working set of the measuring process.

| Measure | Result | How |
|---|---|---|
| Full pipeline, cold process (imports + stack build + scoring), `run_ahp_analysis('data')` | 1.32 s, 1.11 s, 1.09 s (3 runs) | new process each time |
| Full pipeline again in the same process (stack from cache) | 0.066–0.068 s | second `run_ahp_analysis` call |
| Stack build alone, cache bypassed, libraries loaded | 0.22 s (median of 3) | `build_criteria_stack(..., use_cache=False)` |
| Stack fetch from cache | 0.014 ms | second `build_criteria_stack` |
| Re-score after a weight change (`score_stack` with site extraction) | median 0.058 s, max 0.103 s over all 20 scenario × algorithm combinations | |
| Earlier recorded figures | 0.15 s re-score (8 Aug 2026); 0.152 s re-score, 0.23 s stack build, 2.71 s cold start (27 Aug 2026) | `CHANGELOG.md` 2026-08-08 (b); `docs/PAPER_DATA_HANDOFF.md` §15 |
| Map render (`render_map` with all overlays and data layers, as the Map page calls it) | 0.61 s median of 3; page HTML 5.0 MB | |
| Exports | CSV 0.009 s; GeoTIFF 0.023 s; map PNG 0.91 s (814 KB) | |
| Smoke test, end to end | 40–42 s | `python tools/smoke_test.py` |
| Peak memory, pipeline process | 38 MB after imports; 196 MB after a full run; 242 MB after the 4-algorithm comparison; 364 MB after the map PNG export | psapi peak working set |
| Cached stack size | 13.9 MB of arrays | sum of `nbytes`, see 05_design |
| `data/` folder | 434 MB, of which the 11 CHIRPS globals are 23.7–23.8 MB each and `dem.tif` 40.1 MB (unused) | `du -sh data` |
| `outputs/` folder | 46 MB: `figures/` 17 MB, `validation/` 25 MB, `paper/` 43 KB | `du -sh` |

Memory of the running Streamlit server was not measured.

## Data requirements

Measured with `rasterio.open` and `geopandas.read_file` on the files in `data/`.

| Input | Format | Size (px or features) | Resolution | CRS | Type / NoData | Size on disk | Role |
|---|---|---|---|---|---|---|---|
| `boundary.geojson` | GeoJSON | 1 polygon | vector | EPSG:4326 | — | 0.03 MB | Grid extent and district mask |
| `rivers.geojson` | GeoJSON | 776 lines | vector | EPSG:4326 | — | 0.46 MB | Drainage density |
| `rainfall.tif` | GeoTIFF | 32 × 33 | 0.05° | EPSG:4326 | float32, −9999 | <0.1 MB | Rainfall (built by `build_rainfall.py`) |
| `chirps-v3.0.YYYY.tif` × 11 | GeoTIFF | 7200 × 2400 (global band) | 0.05° | EPSG:4326 | float32, NoData **undeclared** | 23.7–23.8 MB each | Inputs to `rainfall.tif` |
| `slope.tif` | GeoTIFF | 1414 × 1533 | 88.0 × 91.4 m | EPSG:32644 | float32, −9999 | 8.7 MB | Slope (degrees) |
| `soil_texture.tif` | GeoTIFF | 571 × 621 | 220.2 × 228.5 m | EPSG:32644 | uint8, 255 | 0.4 MB | Soil texture class |
| `lulc.tif` | GeoTIFF | 287 × 306 | 0.004167° (≈463 m) | EPSG:4326 | uint8, 255 | <0.1 MB | Land cover (IGBP) |
| `population.tif` | GeoTIFF | 142 × 154 | 880.9 × 912.3 m | EPSG:32644 | float32, −99999 | 0.1 MB | Settlement distance |
| `dem.tif` | GeoTIFF | 4297 × 4660 | 29.3 × 30.5 m | EPSG:32644 | int16, −32768 | 40.1 MB | Not used ("100% NoData") |
| `data/interim/mgnrega_all.parquet` | Parquet | 82,289 records, 30 columns | points | lat/lon | — | — | Agreement test and map layer |

Every input is reprojected at run time onto one EPSG:4326 grid of 450 × 422 cells
(about 0.30 × 0.31 km), with 123,555 cells inside the district. Resampling is bilinear
for continuous layers and nearest for categorical ones (`gis_analysis.py:690-699`).

## User roles and assumptions found in the repo

- **User roles:** the repo defines no roles, login or access control. There is one kind
  of user.
- **Who it's for:** the project is named "RWH Site Suitability Planner" (`README.md:1`),
  and exports serve "the formats a planner or report actually needs" (`exports.py:4`).
  Paper §1.1 and §4 describe siting as a screening step before field survey.
- **Assumed workflow:** the user opens `http://localhost:8501` and clicks "Run Suitability
  Analysis" first (`RUNBOOK.md:17`).
- **Assumptions stated in the UI and docs:**
  - MGNREGA works are "category codes, not verified structures"; agreement is "not an
    accuracy measure" (`views/agreement.py`).
  - Low-earthwork and fertile-farmland scenarios are proxies (paper §4.5).
  - Rainfall is scored relative to the district (`criteria.py` §5).

## Constraints

| Constraint | Evidence |
|---|---|
| Open data only, so it can be re-run for any Indian district | paper §3.1 ("Open data is a deliberate constraint") |
| District-level grid, at most 450 cells on the longer side | `gis_analysis.DEFAULT_MAX_GRID_SIZE = 450` (`gis_analysis.py:27`) |
| Six fixed criteria; a criterion's layer may be missing, but a cell needs 80% of the weight | `ahp.AHPEngine.criteria`; `criteria.MIN_WEIGHT_COVERAGE = 0.80` |
| Streamlit `>=1.37.0,<1.62` (`st.dialog`; `st.components.v1.html` deprecated) | `requirements.txt` |
| rasterio `<1.5.0` on Windows | `requirements.txt` version note |
| Python 3.11 on Windows 11 is the configuration recorded as working | `requirements.txt` ("verified working on Python 3.11 / Windows 11") |
| Browser: none specified in the repo. UI checks for this pack used Edge (Chromium) at 1440, 1280, 900 and 390 px | `docs/UI_CHANGES.md`; `07_testing.md` |
| Inputs must be pre-clipped and prepared in desktop GIS (manual step) | paper §3.5; `README.md` ("Place your QGIS exports in `data/`") |
| Runs locally; no deployment, server or database | no Dockerfile, CI or deployment files in the repo |
| Large rasters are not in git | `.gitignore` "Data" block |
