# 02: Technology stack

## Sources

- **Installed versions:** `importlib.metadata.version()` in the project venv, run
  18 Nov 2026.
- **Minimum versions:** `requirements.txt`. There is no `pyproject.toml` and no lock file.
- **Import counts:** an AST scan of all 36 tracked `.py` files, counting import
  statements of third-party top-level modules.

## Languages and runtime

| Technology | Version | Use in this project | Source |
|---|---|---|---|
| Python | 3.11.9 (CPython, 64-bit) | Everything except the browser map scripts | `sys.version` |
| JavaScript | browser | Map panels (`utils/map_panels.js`) and click-to-read data layers (`utils/data_layers.js`), injected into the Folium page | the files themselves |

## Libraries

| Technology | Installed | `requirements.txt` | Import statements | Use in this project |
|---|---|---|---|---|
| Streamlit | 1.61.1 | `>=1.37.0,<1.62` | 9 | Web app: `st.navigation` pages, sidebar widgets, `st.dialog` matrix editor, downloads, `AppTest` in the smoke test |
| Folium | 0.20.0 | `>=0.16.0` | 8 | Interactive Leaflet map (`utils/map_renderer.py`): layers, popups, marker clusters, minimap, measure tool |
| Leaflet | bundled by Folium | — | — | Browser map library under Folium; `map_panels.js` and `data_layers.js` extend it |
| branca | 0.8.2 | not listed (Folium dependency) | 2 | HTML elements and colour maps on the Folium page |
| Jinja2 | 3.1.6 | not listed (Folium dependency) | 2 | Templates for custom map elements |
| GeoPandas | 1.1.4 | `>=0.14.0` | 16 | Boundary and rivers I/O, reprojection of vectors, site and zone GeoDataFrames |
| Rasterio | 1.4.4 | `>=1.3.0,<1.5.0` | 40 | Raster I/O, `reproject` onto the common grid, `rasterize` of the boundary, `features.shapes` vectorising, GeoTIFF export |
| GDAL | 3.10.3 (bundled in the rasterio wheel) | — | 0 (no direct `osgeo` import) | Raster engine under rasterio. Slope was derived with GDAL "Slope" (Horn) in QGIS (paper §3.5) |
| PROJ / pyproj | PROJ 9.5.1, pyproj 3.7.2 | `pyproj>=3.5.0` | 2 | Coordinate transforms (EPSG:4326, EPSG:32644) |
| Fiona / pyogrio | 1.10.1 / 0.13.0 | `fiona>=1.9.0` | 0 | Vector drivers used through GeoPandas |
| Shapely | 2.1.2 | `>=2.0.0` | 19 | Geometry (points, polygons, segmentising rivers) |
| NumPy | 2.4.6 | `>=1.24.0` | 25 | All raster arithmetic, AHP matrix algebra |
| SciPy | 1.17.1 | `>=1.11.0` | 35 | `ndimage.distance_transform_edt` (settlement distance, gap fill), `ndimage.convolve` (drainage density), `stats` (ranks, DeLong normal, Spearman) |
| pandas | 3.0.5 | `>=2.0.0` | 15 | Tables in the app, CSV exports, MGNREGA records (parquet) |
| pyarrow | 24.0.0 | not listed | 0 | Parquet engine for `data/interim/mgnrega_all.parquet` (through pandas) |
| Matplotlib | 3.11.1 | `>=3.8.0` | 54 | Paper figures (`tools/make_figures.py`), map PNG export, agreement PNGs, validation plots |
| Pillow | 12.3.0 | not listed | 4 | PNG encoding of map data-layer overlays (`utils/data_layers.py`) and photo thumbnails for confirmed structures (`tools/build_structure_layer.py`) |
| requests | 2.34.2 | not listed | 2 | MGNREGA pull from Bhuvan (`tools/pull_mgnrega.py`) and the follow-up inspection (`tools/inspect_mgnrega_2.py`) |
| scikit-learn | **not used** | — | 0 | AUC, DeLong, Boyce and kappa are implemented locally in `tools/validate_mgnrega.py` (lines 57–146) |
| QGIS / PyQGIS | 3.44.8 (LTR) | — | 76 (`qgis` imports, all in `tools/qgis_figures.py`) | Print-layout map figures (fig01, fig03, fig04, fig04_boxes, fig07, fig20, fig_hydrology, fig_val_map). Runs under QGIS's own Python, not the venv (docstring lines 3–5). Upstream clipping and slope derivation were also done in QGIS (paper §3.5) |
| Playwright | 1.64.1 (separate scratch environment, not in the repo) | — | — | Used only to collect the screenshots and run the browser test cases for this pack |
| coverage | 7.17.3 (scratch folder, not in the venv) | — | — | Used only to measure smoke-test coverage for this pack (07_testing.md) |

**Not used anywhere in the code:** pytest, ReportLab (not
installed; a planned report is listed in `TODO.md` S4.7), Docker and CI.

## Hardware and OS

Nothing in the repo records the machine the project ran on. `docs/PAPER_DATA_HANDOFF.md`
§15 says "Hardware not characterised". This is the current machine (PowerShell
`Get-CimInstance`, `platform.platform()`):

| Item | Value |
|---|---|
| Model | HP OMEN by HP Gaming Laptop 16-xd0xxx |
| CPU | AMD Ryzen 7 7840HS, 8 cores / 16 threads |
| RAM | 15.3 GB |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU; AMD Radeon 780M (not used by the code) |
| OS | Windows 11 Home Single Language, 10.0.26200 |
| Browser for UI checks | Microsoft Edge (Chromium) via Playwright, headless |

## External data services

URL column, read as follows:
- **No URL given:** the repo and the paper cite the dataset but record no download URL.
- **Repo vs paper:** the URL is labelled with where it was found.

| Dataset | Version used | Source / URL | Where recorded |
|---|---|---|---|
| CHIRPS (rainfall) | v3.0 annual, 2014–2024 | Funk et al. 2015, *Scientific Data* 2:150066. No URL recorded | Paper ref [30]; `build_rainfall.py` |
| HydroSHEDS (DEM, for slope) | 3″ conditioned DEM | Lehner, Verdin & Jarvis 2008, *Eos* 89(10). No URL recorded | Paper ref [31], Table 3 |
| HydroRIVERS (rivers) | v1.0, Asia | Lehner & Grill 2013, *Hydrological Processes* 27(15). No URL recorded | Paper ref [4], Table 3 |
| SoilGrids250m (soil texture) | `TEXMHT_M_sl1`, 2017 release | ISRIC; Hengl et al. 2017, doi:10.1371/journal.pone.0169748 | Paper ref [32]; `criteria.py` lines 74–75 |
| MODIS land cover | MCD12Q1 v6.1, 2024 product, `LC_Type1` | https://doi.org/10.5067/MODIS/MCD12Q1.061 | Paper ref [33]; repo provenance files |
| WorldPop (population) | India 2020 density | Tatem 2017, *Scientific Data* 4:170004. No URL recorded | Paper ref [34] |
| GADM (district boundary) | 4.1, India level 2 | https://gadm.org | Paper ref [3]; `README.md` line 152 |
| Bhuvan Bhugram (MGNREGA geotags) | "Accepted Geotags" report, pulled 4 Oct 2026 | https://bhuvan-app2.nrsc.gov.in/bhugram/bhugram_dashboard/ ; report endpoint `…/php/reports/accepted_geotags.php` | Paper ref [37]; `tools/pull_mgnrega.py`; `data/raw/mgnrega/PROVENANCE.md` |
| CGWB aquifer mapping report (Chandrapur) | NAQUIM 2021 | https://cgwb.gov.in/cgwbpnm/publication-detail/209 | Paper ref [1]; `data/raw/cgwb/PROVENANCE.md` |
| GSDA groundwater resources report | 2022–23 | https://gsda.maharashtra.gov.in/wp-content/uploads/2025/02/GWRE-State-Report-2022-23_compressed.pdf | `data/raw/gsda/PROVENANCE.md` |
| OpenStreetMap (named rivers) | Overpass query | https://overpass-api.de/api/interpreter | `data/raw/osm_rivers/PROVENANCE.md` |
| Census 2011 taluka outlines | via datta07/INDIAN-SHAPEFILES | https://github.com/datta07/INDIAN-SHAPEFILES | Paper ref [6]; `data/raw/talukas/PROVENANCE.md` |
| Survey of India outline (Fig. 1) | via DataMeet | https://github.com/datameet/maps | Paper ref [5] |
| Basemap tiles | Esri dark grey, OpenStreetMap | Loaded by the browser at view time | `utils/map_renderer.py` (layer box: "Dark grey (Esri)", "OpenStreetMap") |
