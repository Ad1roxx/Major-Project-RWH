# RUNBOOK — How to run everything

Every command in the project, what it does, what it writes, and how long it
takes. All commands run **from the repo root** (the folder containing `app.py`;
on the current machine `$env:USERPROFILE\Documents\rwh-project\major-project-rwh`).

---

## Quick start (machine already set up)

```powershell
cd $env:USERPROFILE\Documents\rwh-project\major-project-rwh
venv\Scripts\Activate.ps1
streamlit run app.py
```

Open `http://localhost:8501`. **Click "Run Suitability Analysis"** in the sidebar;
every page shows a prompt until you do. `Ctrl+C` in the terminal stops the app.

Expected after the run: High 6.4 % (735 km²), 25 candidate sites, rank 1 scoring
0.957, and "Consistency Ratio 0.0236 — acceptable" in the sidebar (the paper's
0.0235 is unrounded; the app rounds the editable matrix to 3 decimals on purpose).

The map's background tiles load from the internet. Offline, the numbers and the
other pages still work, but the map can appear blank.

---

## Set up on a new machine

Needs Git and Python 3.11 (`py -3.11 --version`). Install both for your user only;
no admin rights are needed. Run once, in a normal (not administrator) PowerShell:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned     # lets venv activation run
git clone https://github.com/Ad1roxx/Major-Project-RWH.git $env:USERPROFILE\Documents\rwh-project\major-project-rwh
cd $env:USERPROFILE\Documents\rwh-project\major-project-rwh
py -3.11 -m venv venv
venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-lock.txt     # exact versions known to work
pip check                                # must say "No broken requirements found."
python -P tools/restore_grid_layers.py --verify   # must end with VERIFY PASSED
```

**The last step matters.** The five input rasters (`data/rainfall.tif`,
`slope.tif`, `soil_texture.tif`, `lulc.tif`, `population.tif`) are git-ignored, so
a fresh clone has none. Without them the app still runs but silently drops those
criteria and shows wrong numbers (see Troubleshooting). `restore_grid_layers.py` rebuilds
them from the analysis-grid copies tracked in
`outputs/figures/qgis/inputs/raw_*.tif` and checks the baseline result. See
`data/RESTORED_FROM_GRID.md` for what that means for the paper numbers.

Optional, only for `build_rainfall.py` and the per-year rainfall section of
`tools/paper_figures.py`: download the 11 CHIRPS v3.0 annual files
(`chirps-v3.0.2014.tif` … `2024.tif`, from
`https://data.chc.ucsb.edu/products/CHIRPS/v3.0/annual/global/tifs/`) and run

```powershell
python -P tools/prep_inputs.py --only rainfall --chirps-dir <folder with the 11 files>
```

This reproduces the paper's rainfall layer exactly. Its docstring explains why the
other layers keep the grid copies.

If a newly installed `git`, `py` or `streamlit` is "not recognized", the terminal
started before the install. Close and reopen it (in VS Code, restart VS Code), or run:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','User') + ';' + [Environment]::GetEnvironmentVariable('Path','Machine')
```

---

## Check that everything works (before a demo)

```powershell
pip check                          # environment intact
python algorithms.py               # High % 6.44 / 5.65 / 6.04 / 4.92
python -P tools/smoke_test.py      # must end with "all checks passed" (~1 min)
python exports.py                  # fallback PNG: outputs/rwh_suitability_map.png
streamlit run app.py
```

The smoke test and the app print many Streamlit deprecation warnings; they are
harmless. The step-by-step demo script is `docs/DEMO_CHECKLIST.md`.

---

## Environment

The project venv lives **inside** the project: `venv\`.

```powershell
venv\Scripts\Activate.ps1                # PowerShell
venv\Scripts\activate.bat                # cmd.exe
pip install -r requirements-lock.txt     # first time, or after pulling changes
```

`requirements-lock.txt` pins the exact versions that work (Python 3.11.9, Windows
11). `requirements.txt` holds the looser ranges.

If PowerShell refuses to run the activation script, skip activating and call the
interpreter directly — every command below works this way too:

```powershell
venv\Scripts\python.exe -m streamlit run app.py
venv\Scripts\python.exe exports.py
```

---

## Command reference

| Command | What it does | Writes | Time |
|---|---|---|---|
| `streamlit run app.py` | Interactive app: map, ranked sites, scenarios, algorithm picker, exports, sensitivity | — | ~2 s per run |
| `python exports.py` | Exports the baseline result in every format | 5 files → `outputs/` | ~3 s |
| `python sensitivity.py` | Three analyses: ±20% one-way perturbation, map removal (Lodwick), single-parameter effective weights | — (stdout) | ~3.7 s |
| `python algorithms.py` | Runs all 4 algorithms, prints comparison + weights | — (stdout) | ~2.8 s |
| `python derived_maps.py` | Drainage density, Curve Number, runoff depth, runoff coefficient | 4 GeoTIFF + 1 PNG → `outputs/` | ~4 s |
| `python build_rainfall.py` | Rebuilds the mean annual rainfall surface from the CHIRPS globals. Needs the 11 `chirps-v3.0.*.tif` files in `data/` (see "Set up on a new machine") | `data/rainfall.tif` | ~5 s |
| `python -P tools/restore_grid_layers.py [--verify] [--force]` | Restores the five git-ignored input rasters from the tracked grid copies; `--verify` checks the baseline (High 6.44 %, rank 1 0.957) | `data/*.tif` + `data/RESTORED_FROM_GRID.md` | ~2 s |
| `python -P tools/prep_inputs.py --only rainfall` | Rebuilds the input rasters from the source products (CHIRPS, HydroSHEDS, SoilGrids, WorldPop, MODIS). Only the rainfall rebuild reproduces the paper; see its docstring | `data/*.tif` (old ones copied to `--backup-dir`) | ~10 s rainfall; minutes for all |
| `python -P tools/rebuild_pull_log.py` | Rebuilds the git-ignored `data/raw/mgnrega/pull_log.json` from the tracked `PROVENANCE.md` (32 requests). Needed by `validate_mgnrega.py` | `data/raw/mgnrega/pull_log.json` | <1 s |
| `python consensus.py` | Consensus sites + agreement across algorithms and scenarios | — (stdout) | ~3 s |
| `python consensus.py --write` | Same, plus CSV + agreement PNG per axis | 4 files → `outputs/` | ~5 s |
| `python validation.py` | ROC-AUC against known structures | — (stdout) | ~2 s |
| `python tools/inspect.py <path>` | Profiles any data file without dumping it | — (stdout) | <1 s |
| `python tools/paper_figures.py` | Every number and figure dataset cited in the paper, by section | — (stdout) | ~25 s |
| `python tools/paper_figures.py --csv-dir DIR` | Same, plus machine-readable CSVs per section | 12 CSVs → DIR | ~30 s |
| `python tools/ahp_audit.py` | AHP matrix audit: consistency diagnostic, perturbation, Monte Carlo | — (stdout) | ~70 s |
| `python -P tools/smoke_test.py` | End-to-end app test: loads the script, runs the analysis, switches scenario and algorithm, clicks every button. Ends with "all checks passed" | — (exit 0/1) | ~1 min |
| `python -P tools/make_figures.py [--only N]` | The 17 generated paper figures | PNG → `outputs/figures/` | ~1–2 min |
| `python -P tools/build_figure_data.py` | Figure datasets and captions, then the figures | `FIGURE_DATA.md` + PNGs | ~2 min |
| `python -P tools/validate_mgnrega.py` | Agreement of all 20 surfaces with MGNREGA water works, plus the CGWB comparison (seed 42). **Needs the photo-audit files in `reports/photo_audit/`, lost in Dec 2026; use `--no-audit`** | `outputs/validation/` + `fig_val_roc/scores/gain.png` | ~1.5 min |
| `python -P tools/validate_mgnrega.py --no-audit` | The same agreement test without the lost `reports/photo_audit/` files: presence set read from the tracked `outputs/validation/presences_final.gpkg` (3,119 works), labelling-agreement and photo-confirmed steps skipped, no figures. Needs `python exports.py` and `python -P tools/rebuild_pull_log.py` first | `outputs/validation_rerun/` (git-ignored) | ~1.5 min |
| `python -P tools/build_reaudit.py` | Builds the re-audit labelling set (seed 20261208): 240 photos from the public geotag links, re-encoded without GPS metadata, random IDs R001–R240, `key.csv` for the coordinator, and one zip per labeller (`RWH_photo_labelling_A.zip`, `_B.zip`) holding `1_READ_ME_FIRST.txt`, `2_viewer.html`, `3_label_guide.txt`, a blank `labels_<X>.csv` and `photos/`. Rerunning gives the same IDs (photos are cached). Protocol: `docs/PHOTO_LABELLING_PROTOCOL_REAUDIT.md` | `reports/photo_audit/reaudit/` (git-ignored) | ~10 min first run (downloads) |
| `python -P tools/validate_mgnrega.py --reaudit reports/photo_audit/reaudit` | The full agreement test with the re-audit: checks both returned sheets (`reaudit/returned/labels_A.csv`, `labels_B.csv`) for format, computes raw agreement and kappa, applies the strict rule, and reruns every metric and figure | `outputs/validation_reaudit/` | ~1.5 min |
| `python -P tools/prep_map_layers.py` | Inputs for the QGIS figures (outlines, grid window, scores, method maps, consensus) | `outputs/figures/qgis/inputs/` | ~1 min |
| `"C:\Program Files\QGIS 3.44.8\bin\python-qgis-ltr.bat" -P tools/qgis_figures.py <fig01\|fig03\|fig04\|fig07\|fig20\|hydrology\|fig_val_map>` | QGIS-rendered map and diagram figures; **runs in QGIS's Python, not the venv** | PNG + editable `.qgz` | ~20 s each |
| `python tools/pull_mgnrega.py` | Re-pulls the Bhuvan geotags (already saved; do not re-run without need) | `data/raw/mgnrega/` | ~2 min |
| `python -P tools/inspect_mgnrega.py` / `inspect_mgnrega_2.py` | Inspection reports and the 240-photo audit sample | `reports/` | <1 min |
| `python -P tools/build_structure_layer.py` | Photo-confirmed structures and thumbnails for the web map. **Cannot run now: its inputs in `reports/photo_audit/` were lost in Dec 2026** | `reports/photo_audit/map_layer/` (git-ignored) | <1 min |
| `python setup_data.py` | Standardises QGIS export filenames | ⚠ **renames files in `data/`** | — |

### Useful flags

```powershell
python derived_maps.py --storm-mm 120        # different design storm (default 100)
python build_rainfall.py --years 2015 2024   # restrict the year range
python validation.py --structures path.geojson
python tools/inspect.py data/rivers.geojson --rows 5
python tools/paper_figures.py --section 9     # one section only
python tools/ahp_audit.py --part C            # Monte Carlo only
python tools/inspect.py data/soil_texture.tif --cols ORD_STRA,LENGTH_KM
```

### Running the pipeline without the app

There is no CLI wrapper for the analysis itself. To get numbers straight out:

```powershell
python -c "from gis_analysis import run_ahp_analysis; r=run_ahp_analysis('data'); print(r['area_statistics'])"
```

For a specific scenario or algorithm:

```powershell
python -c "from gis_analysis import build_criteria_stack, score_stack; from ahp import ahp_engine; from algorithms import weights_for_algorithm; s=build_criteria_stack('data'); w,agg,_=weights_for_algorithm('AHP + TOPSIS', ahp_engine.matrix, ahp_engine.criteria); r=score_stack(s,w,aggregator=agg); print(r['area_statistics'])"
```

---

## Common workflows

**Regenerate every figure and table for the report**
```powershell
python exports.py          # suitability map PNG + site table CSV/GeoJSON + GeoTIFFs
python derived_maps.py     # hydrology 4-panel figure
python sensitivity.py      # sensitivity table
python algorithms.py       # algorithm comparison table (incl. Spearman)
python consensus.py --write # consensus tables + agreement maps
```
Everything lands in `outputs/`, except the stdout tables which you copy.

**I replaced a file in `data/`**
The criteria stack is cached in memory per process, so just restart the app or
the script. Within one Python session, call
`gis_analysis.clear_stack_cache()`.

**I want to check what's inside a data file**
```powershell
python tools/inspect.py data/rainfall.tif
python tools/inspect.py data/rivers.geojson --rows 3
```
Never open rasters by reading them wholesale — this prints ~20 lines instead.

**Demo**
Follow `docs/DEMO_CHECKLIST.md`. In short: start the app, click Run, then walk
through Map (zone statistics, map) → Candidate sites → change Scenario in the
sidebar (re-scores in ~0.15 s) → change Algorithm → Robustness (Run sensitivity,
Compare all algorithms) → Agreement with recorded works → Method (download the CSV).
Run `python exports.py` beforehand so `outputs/rwh_suitability_map.png` is there
as a fallback.

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'rasterio._base'`** (or `pandas._libs...`,
`shapely.lib`, `pyproj._context`, `fiona._env`)
Compiled extensions are missing — a damaged install. Rebuild the venv:
```powershell
Remove-Item -Recurse -Force venv
py -3.11 -m venv venv
venv\Scripts\python.exe -m pip install -r requirements-lock.txt
```
`requirements.txt` pins `rasterio<1.5.0`; **1.5.0 was the version that broke.**

**The result is wrong (e.g. High 23 % instead of 6.4 %) and the notes say
"Slope raster missing — criterion excluded"**
The input rasters are git-ignored, so a fresh clone or a new worktree has none.
The analysis does **not** stop: it drops each missing criterion, renormalises the
weights and runs on what is left (with all five missing, only drainage density,
1 of 6 criteria). Run `python -P tools/restore_grid_layers.py --verify` and check
that it prints VERIFY PASSED.

**The map is blank but the numbers show**
The basemap tiles and map library load from the internet. Check the connection;
show `outputs/rwh_suitability_map.png` meanwhile.

**`git`, `py` or `streamlit` "is not recognized"**
The terminal was opened before the program was installed. Reopen it (restart VS
Code if it is a VS Code terminal), or reload PATH as shown in "Set up on a new
machine".

**`module 'inspect' has no attribute 'cleandoc'`**
Something re-added the `tools/` directory to `sys.path`. `tools/inspect.py`
shadows Python's standard-library `inspect` module; the file strips its own
directory from `sys.path` at the top to prevent this. Don't remove those lines.

**PowerShell won't run `Activate.ps1`**
Use `venv\Scripts\python.exe <script>` directly, or
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

**Streamlit port already in use**
`streamlit run app.py --server.port 8502`

**"ValueError: assignment destination is read-only"**
Fixed 2026-08-12. `st.data_editor` returns a DataFrame backed by a read-only
buffer, so the matrix editor must copy with `np.array(..., copy=True)` before
enforcing reciprocity. If it reappears, something changed `np.array` back to
`np.asarray` in `app.py`.

**The app is light, or the sidebar looks wrong**
The dark theme is in `.streamlit/config.toml`, which Streamlit only reads from the
folder you start it in. Start it from the repo root.

**Map panels start collapsed, or stay collapsed**
They start collapsed when the map is under 900 px wide, and then remember your
choice in the browser. Click a panel's header to change it.

**I changed the app and want to know it still works**
`python -P tools/smoke_test.py`. Note that `streamlit run app.py` starting
successfully proves very little — the script body does not execute until a
browser connects.

**The app shows an old result after I changed weights**
It re-scores automatically when the weight vector changes. If it looks stuck,
press "Run Suitability Analysis" again.

**Unicode errors when piping output on Windows**
`$env:PYTHONIOENCODING="utf-8"` before the command.

---

## What does not exist

Listed so nobody hunts for them:

- **No test framework.** There is no pytest configuration. `tools/smoke_test.py`
  is a standalone script — run it directly, not via pytest.
- **No report generation.** ReportLab is not in the project.
- **No machine learning.** scikit-learn is not installed; there is no model.
- **No verified-structure inventory.** `validation.py` runs but reports
  `missing_data` until `data/rwh_structures.geojson` exists. The agreement test
  against recorded MGNREGA works is `tools/validate_mgnrega.py` (AUC 0.661).
- **No photo-audit files.** `reports/photo_audit/` (photos, blinding key, label
  sheets) was lost in Dec 2026 and cannot be regenerated; its results are in
  `outputs/validation/VALIDATION_NUMBERS.txt`.

---

## Where things are documented

| Question | File |
|---|---|
| Why is a threshold set to that value? | `docs/METHODOLOGY.md` |
| What changed, when, and why? | `CHANGELOG.md` |
| What is still to do? | `TODO.md` |
| Numbers and structure for the paper | `docs/PAPER_GUIDE.md` |
| Data handed to the paper draft | `docs/PAPER_DATA_HANDOFF.md` |
| How to give the demo | `docs/DEMO_CHECKLIST.md` |
| Where the final deck, report and paper files are | `docs/deliverables/README.md` |
| Why the AHP matrix is defensible | `docs/AHP_MATRIX_AUDIT.md` |
| How to validate against real structures | `docs/VALIDATION_PROTOCOL.md` |
| Project overview and setup | `README.md` |
