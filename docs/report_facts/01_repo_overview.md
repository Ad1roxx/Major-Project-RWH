# 01: Repository overview

- **Repository:** `github.com/Ad1roxx/Major-Project-RWH`, branch `main`, commit `b7e8afe`.
- **When collected:** 18 Nov 2026.
- **Sources:** the commands are given beside each fact. "Tracked" means in git
  (`git ls-files`); there are 372 tracked files.

## Directory tree (two levels)

Source: directory listing filtered against `git ls-files`. `venv/`, `.git/` and
`__pycache__/` are omitted. Folder purposes come from the
`.gitignore` comments and each file's docstring.

| Path | Tracked | Purpose |
|---|---|---|
| `.streamlit/config.toml` | yes | Fixed dark theme for the app |
| `app.py` | yes | Streamlit entry point: page set-up, shared sidebar, scoring, navigation |
| `views/` | 5 files | The five app pages: `map.py`, `sites.py`, `robustness.py`, `agreement.py`, `method.py` |
| `utils/` | 8 files | Page helpers (`ui.py`), Folium map (`map_renderer.py`), map data layers (`data_layers.py`, `data_layers.js`), map panels (`map_panels.js`), MGNREGA works layer (`structures.py`), criterion labels (`labels.py`) |
| `gis_analysis.py` | yes | Grid, mask, reprojection, gap fill, distance and density, overlay, classification, candidate sites. Stage 1 `build_criteria_stack`, stage 2 `score_stack` |
| `criteria.py` | yes | Every 0–1 scoring rule, threshold, ramp anchor and lookup table |
| `ahp.py` | yes | Pairwise matrix, AHP weights, consistency ratio, the five scenario presets |
| `algorithms.py` | yes | WLC and TOPSIS aggregators, Fuzzy-AHP weights, the four-algorithm comparison |
| `sensitivity.py` | yes | ±delta perturbation, map removal, level contribution, Pratt variance share |
| `consensus.py` | yes | Borda consensus sites and agreement rasters across algorithms or scenarios |
| `derived_maps.py` | yes | SCS Curve Number, runoff depth and coefficient, drainage density GeoTIFFs |
| `exports.py` | yes | Result to CSV, GeoJSON, GeoTIFF and PNG, with provenance |
| `build_rainfall.py` | yes | Builds `data/rainfall.tif` from 11 CHIRPS v3.0 annual rasters |
| `validation.py` | yes | ROC-AUC harness for a structure layer (`data/rwh_structures.geojson`, which does not exist) |
| `setup_data.py` | yes | Renames QGIS exports to the fixed names in `data/`. |
| `tools/` | 13 files | CLIs: smoke test, paper numbers, figures (matplotlib and QGIS), AHP audit, data profiler, MGNREGA pull, inspection and validation |
| `data/` | 21 tracked | Inputs. Only the GeoJSONs and small extracts are tracked; `data/*.tif` and shapefiles are git-ignored (`.gitignore` "Data" block) |
| `data/raw/` | partly | Downloaded sources with `PROVENANCE.md` files. MGNREGA raw JSON is git-ignored because it holds observer names |
| `data/interim/` | yes | `mgnrega_all.parquet` (82,289 records, observer names dropped) and the coordinate rejects |
| `outputs/` | 100 tracked | Figures (`outputs/figures/`), paper tables (`outputs/paper/`) and small validation outputs. Everything else there is regenerable and ignored |
| `docs/` | 105 tracked | Methodology, figure specs, paper notes, protocols, UI plan, inventory and screenshots |
| `paper_pack/`, `paper_pack_v5/`, `review_pack/` | yes | Drafting packs for paper versions 4 and 5 and the figure review |
| `reports/` | 2 tracked | MGNREGA inspection reports. `reports/photo_audit/` is untracked (audit photos) |
| `CHANGELOG.md` | yes | Dated record of every change since 2026-07-29 |
| `README.md`, `RUNBOOK.md`, `START_HERE.md`, `TODO.md` | yes | Overview and setup, every command, onboarding route, backlog |
| `requirements.txt` | yes | Python dependencies with version notes |

Second-level listing (generated):

```
.streamlit/  (1 tracked files)
    config.toml
CHANGELOG.md
FINAL_PRESENTATION_SCRIPT.pdf
PRESENTATION_UPDATE_BRIEF.md
README.md
RUNBOOK.md
START_HERE.md
TODO.md
ahp.py
algorithms.py
app.py
build_rainfall.py
consensus.py
criteria.py
data/  (21 tracked files)
    Clipped_rivers.cpg  [untracked]
    Clipped_rivers.dbf  [untracked]
    Clipped_rivers.prj  [untracked]
    Clipped_rivers.qmd  [untracked]
    Clipped_rivers.shp  [untracked]
    Clipped_rivers.shx  [untracked]
    boundary.geojson
    chirps-v3.0.2014.tif  [untracked]
    chirps-v3.0.2015.tif  [untracked]
    chirps-v3.0.2016.tif  [untracked]
    chirps-v3.0.2017.tif  [untracked]
    chirps-v3.0.2018.tif  [untracked]
    chirps-v3.0.2019.tif  [untracked]
    chirps-v3.0.2020.tif  [untracked]
    chirps-v3.0.2021.tif  [untracked]
    chirps-v3.0.2022.tif  [untracked]
    chirps-v3.0.2023.tif  [untracked]
    chirps-v3.0.2024.tif  [untracked]
    dem.tif  [untracked]
    interim/
    lulc.tif  [untracked]
    lulc.tif.aux.xml  [untracked]
    osm_water_candidates_UNVERIFIED.geojson
    population.tif  [untracked]
    population.tif.aux.xml  [untracked]
    rainfall.tif  [untracked]
    rainfall.tif.aux.xml  [untracked]
    rainfall_previous.tif  [untracked]
    raw/
    rivers.geojson
    slope.tif  [untracked]
    slope.tif.aux.xml  [untracked]
    soil_texture.tif  [untracked]
    soil_texture.tif.aux.xml  [untracked]
derived_maps.py
docs/  (105 tracked files)
    AHP_MATRIX_AUDIT.md
    FIGURE_REVIEW_PROTOCOL.md
    FIGURE_SPECS.md
    METHODOLOGY.md
    PAPER_DATA_HANDOFF.md
    PAPER_GUIDE.md
    PAPER_REVISIONS.md
    PHOTO_LABELLING_GUIDE.md
    PHOTO_LABELLING_PROTOCOL.md
    RESEARCH_CONTEXT.md
    SOIL_LEGEND_CORRECTION.md
    UI_CHANGES.md
    UI_INVENTORY.md
    UI_OVERHAUL_PLAN.md
    VALIDATION_PROTOCOL.md
    archive/
    ppt_update/  [untracked]
    presentation/
    ui_after/
exports.py
gis_analysis.py
outputs/  (100 tracked files)
    agreement_algorithms.png  [untracked]
    agreement_scenarios.png  [untracked]
    consensus_algorithms.csv  [untracked]
    consensus_scenarios.csv  [untracked]
    curve_number.tif  [untracked]
    curve_number.tif.aux.xml  [untracked]
    derived_hydrology.png  [untracked]
    drainage_density.tif  [untracked]
    drainage_density.tif.aux.xml  [untracked]
    figures/
    paper/
    runoff_coefficient.tif  [untracked]
    runoff_depth.tif  [untracked]
    runoff_depth.tif.aux.xml  [untracked]
    rwh_sites.csv  [untracked]
    rwh_sites.geojson  [untracked]
    rwh_suitability.tif  [untracked]
    rwh_suitability_classified.tif  [untracked]
    rwh_suitability_classified.tif.aux.xml  [untracked]
    rwh_suitability_map.png  [untracked]
    validation/
paper_pack/  (22 tracked files)
    DRAFTING_BRIEF.md
    FIGURE_DATA.md
    PAPER_NUMBERS.txt
    PAPER_REVISIONS.md
    SOIL_LEGEND_CORRECTION.md
    figures/
paper_pack_v5/  (50 tracked files)
    CGWB_FINDINGS.md
    DATA_PROVENANCE.md
    DRAFTING_BRIEF.md
    FIGURE_INDEX.md
    PAPER_NUMBERS.txt
    README.md
    REVIEWER_RESPONSES.md
    TABLE2_CODING.md
    V5_VERIFICATION.md
    VALIDATION_FINDINGS.md
    figures/
    supporting/
    validation/
reports/  (2 tracked files)
    mgnrega_inspection.md
    mgnrega_inspection_2.md
    photo_audit/  [untracked]
requirements.txt
review_pack/  (23 tracked files)
    FIGURE_DATA.md
    FIGURE_REVIEW_PROTOCOL.md
    FIGURE_SPECS.md
    PAPER_REVISIONS.md
    START_HERE.md
    figures/
sensitivity.py
setup_data.py
tools/  (13 tracked files)
    ahp_audit.py
    build_figure_data.py
    build_structure_layer.py
    inspect.py
    inspect_mgnrega.py
    inspect_mgnrega_2.py
    make_figures.py
    paper_figures.py
    prep_map_layers.py
    pull_mgnrega.py
    qgis_figures.py
    smoke_test.py
    validate_mgnrega.py
utils/  (8 tracked files)
    __init__.py
    data_layers.js
    data_layers.py
    labels.py
    map_panels.js
    map_renderer.py
    structures.py
    ui.py
validation.py
views/  (5 tracked files)
    agreement.py
    map.py
    method.py
    robustness.py
    sites.py
```

## Lines of code

`cloc` is not installed (`which cloc`: not found). These counts cover tracked files only,
with a script counting lines per extension. Comment lines are those starting with `#`
(Python) or `//` (JavaScript).

| Language | Files | Lines | Blank | Comment lines | Code lines |
|---|---|---|---|---|---|
| Markdown | 68 | 27,640 | 5,748 | 0 |  |
| Python | 36 | 16,258 | 2,140 | 1,365 | 12,753 |
| Text | 7 | 1,469 | 218 | 0 |  |
| JavaScript | 2 | 535 | 49 | 35 | 451 |
| TOML | 1 | 10 | 1 | 0 |  |

The biggest Python files are `tools/make_figures.py` (3,821 lines), `tools/qgis_figures.py`
(1,330), `tools/paper_figures.py` (1,080) and `gis_analysis.py` (1,024).

## Entry points

| What | Command (repo root, venv active) | Source |
|---|---|---|
| Install | `python -m venv venv`, then `venv\Scripts\activate` and `pip install -r requirements.txt` | README "Setup" |
| Run the app | `streamlit run app.py`, then open `http://localhost:8501` and click "Run Suitability Analysis" | README |
| Run the pipeline without the UI | `python -c "from gis_analysis import run_ahp_analysis; r=run_ahp_analysis('data'); print(r['area_statistics'])"` | `docs/PAPER_DATA_HANDOFF.md` "Reproduction" |
| Rebuild rainfall | `python build_rainfall.py` | README |
| Hydrology surfaces | `python derived_maps.py [--storm-mm N]` | README |
| Exports | `python exports.py`, which writes 5 files to `outputs/` | README |
| Sensitivity, algorithms, consensus | `python sensitivity.py` · `python algorithms.py` · `python consensus.py --write` | README |
| Every paper number and table | `python tools/paper_figures.py [--section N] [--csv-dir outputs/paper]` | `tools/paper_figures.py` docstring |
| Paper figures (matplotlib) | `python tools/make_figures.py`, or `python tools/build_figure_data.py` to rebuild all and write `review_pack/FIGURE_DATA.md` | Docstrings of both |
| Map layers for QGIS figures | `python tools/prep_map_layers.py` | Paper, "Data availability" |
| QGIS figures | `"C:\Program Files\QGIS 3.44.8\bin\python-qgis-ltr.bat" -P tools/qgis_figures.py fig07` (or `fig01`, `fig03`, `fig04`, `fig04_boxes`, `fig20`, `hydrology`, `fig_val_map`) | `tools/qgis_figures.py` lines 3–5 and 1327 |
| Agreement test | `python tools/validate_mgnrega.py` | Paper, "Data availability" |
| AHP audit | `python tools/ahp_audit.py` | internal notes |
| Smoke test | `python tools/smoke_test.py`, which exits 0 or 1 | Its docstring |

## README run instructions (quoted)

From `README.md`, section "⚙️ Setup":

````
```bash
cd rwh_gis_assistant
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
```

> **Windows note:** GeoPandas and Rasterio can be awkward to install with pip.
> If you hit build errors, use conda instead:
> `conda install geopandas rasterio folium streamlit numpy pandas shapely pyproj fiona scipy`

Place your QGIS exports in `data/`, then normalise their filenames:

```bash
python setup_data.py
```

Build the mean annual rainfall surface from the CHIRPS annual downloads
(reads only the district window from each global raster):

```bash
python build_rainfall.py
```

Optionally generate the derived hydrological surfaces (drainage density, Curve
Number, runoff depth and runoff coefficient) into `outputs/`:

```bash
python derived_maps.py            # 100 mm design storm by default
python derived_maps.py --storm-mm 120
```

Export all artefacts, or run the sensitivity sweep, from the command line:

```bash
python exports.py         # writes 5 files to outputs/
python sensitivity.py     # 12-run ±20% sweep, ~1.6 s
python algorithms.py      # compare all 4 algorithms, ~2.8 s
python consensus.py --write  # consensus sites + agreement maps
python validation.py      # ROC-AUC (needs data/rwh_structures.geojson)
```

Run the app:

```bash
streamlit run app.py
```

Then open `http://localhost:8501`.
````

A fresh clone can't run the pipeline as is: `data/*.tif` is git-ignored (297 MB per
`.gitignore`; `du -sh data` gives 434 MB including the raw folders here).
