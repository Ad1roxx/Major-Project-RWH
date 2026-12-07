# 08: Results assets

## Figures

Sources for this inventory:
- **Files:** `outputs/figures/` (28 PNGs, all tracked, 300 dpi).
- **Which script writes each file:**
  - `_save(fig, N, …)` calls in `tools/make_figures.py`;
  - the figure dispatcher in `tools/qgis_figures.py` (line 1327);
  - `savefig` calls in `tools/validate_mgnrega.py` (lines 600, 621, 647).
- **Paper number:** matched by file name against `paper_pack_v5/FIGURE_INDEX.md`, and by
  caption against `RWH_PAPER_FINAL (2).pdf`.

| File | Shows | Made by | Paper figure |
|---|---|---|---|
| `fig01.png` | Study area: India, Maharashtra, grid window, district with talukas and rivers | `tools/qgis_figures.py fig01` | Fig. 1 |
| `fig02.png` | Normalisation compared: min–max vs ramp (slope) and code-number vs lookup (land cover) | `tools/make_figures.py` `fig_02` | Fig. A4 |
| `fig03.png` | Preprocessing chain: seven sources to one grid and six criteria | `tools/qgis_figures.py fig03` | Fig. A1 |
| `fig04.png` | Illustrated framework (stage 1 cached, stage 2 per variant, effects, consensus) | `tools/qgis_figures.py fig04` | Fig. 2 |
| `fig04_boxes.png` | Earlier two-stage box diagram | `tools/qgis_figures.py fig04_boxes` | Fig. A14 |
| `fig05.png` | Six scoring functions over variable histograms | `tools/make_figures.py` `fig_05` | Fig. A2 |
| `fig06.png` | Six scored criterion surfaces | `tools/make_figures.py` `fig_06` | Fig. 3 |
| `fig07.png` | Baseline suitability map, 25 numbered sites, rank-1 inset | `tools/qgis_figures.py fig07` | Fig. 4 |
| `fig08.png` | Step vs ramp distributions under both soil legends | `tools/make_figures.py` `fig_08` | Fig. A3 |
| `fig09.png` | 25 sites across six criterion scores (parallel coordinates) | `tools/make_figures.py` `fig_09` | Fig. A5 |
| `fig10.png` | Four method variants, classified | `tools/make_figures.py` `fig_10` | Fig. 5 |
| `fig11.png` | Factorial interaction, High share | `tools/make_figures.py` `fig_11` | Fig. 6 |
| `fig12.png` | Effect sizes: analyst decisions vs algorithm effects | `tools/make_figures.py` `fig_12` | Fig. 7 |
| `fig13.png` | ECDF and class transitions, WLC vs TOPSIS | `tools/make_figures.py` `fig_13` | Fig. A6 |
| `fig14.png` | Percentile-rank difference map and distance-to-boundary profile | `tools/make_figures.py` `fig_14` | Fig. A7 |
| `fig15.png` | Scenario weights and High share | `tools/make_figures.py` `fig_15` | Fig. 8 |
| `fig16.png` | Agreement rasters across algorithms and scenarios | `tools/make_figures.py` `fig_16` | Fig. 9 |
| `fig17.png` | Sensitivity: perturbation, retention, removal | `tools/make_figures.py` `fig_17` | Fig. 10 |
| `fig18.png` | Level contribution vs variance share | `tools/make_figures.py` `fig_18` | Fig. 11 |
| `fig19.png` | Criterion correlation heatmap | `tools/make_figures.py` `fig_19` | Fig. A10 |
| `fig20.png` | Model to field (what this study covers) | `tools/qgis_figures.py fig20` | Fig. A11 |
| `fig21.png` | Ranking vs cutoff cell partition | `tools/make_figures.py` `fig_21` | Fig. A8 |
| `fig22.png` | Stability vs suitability | `tools/make_figures.py` `fig_22` | Fig. A9 |
| `fig_hydrology.png` | Drainage density and Curve Number classes with runoff | `tools/qgis_figures.py hydrology` | Fig. A13 |
| `fig_val_roc.png` | ROC curves, four methods | `tools/validate_mgnrega.py` (line 600) | Fig. 12(a) |
| `fig_val_gain.png` | Area share vs works share per class | `tools/validate_mgnrega.py` (line 647) | Fig. 12(b) |
| `fig_val_scores.png` | Score distributions at works vs background | `tools/validate_mgnrega.py` (line 621) | Fig. A12 |
| `fig_val_map.png` | Works over baseline classes, with block lines | `tools/qgis_figures.py fig_val_map` | Fig. 13 |

Other figure files:
- **QGIS projects:** `outputs/figures/qgis/` holds an editable project (`.qgz`) for each
  QGIS figure (9 files), plus `outputs/figures/qgis/inputs/` (41 layer files written by
  `tools/prep_map_layers.py`).
- **Copies:** `paper_pack/figures/`, `paper_pack_v5/figures/` and `review_pack/figures/`
  hold copies of the figure set for each drafting stage.
- **Not in the paper:**
  - `outputs/derived_hydrology.png` (`derived_maps.py`, line 268);
  - `outputs/agreement_algorithms.png` and `agreement_scenarios.png`
    (`consensus.py write_outputs`, line 332);
  - `outputs/rwh_suitability_map.png` (`exports.py`).
  These are git-ignored.
- **App screenshots:** `docs/ui_after/phase1/`, `phase2/`, `phase3/`, and
  `docs/report_facts/screenshots/` (this pack).

## Tables (CSV, GeoJSON and similar)

Row counts exclude header and `#` comment lines. The paper-table CSVs are written by
`python tools/paper_figures.py --csv-dir outputs/paper`, at the line shown.

| File | Rows | Shows | Made by | In git |
|---|---|---|---|---|
| `outputs/rwh_sites.csv` | 25 | Baseline sites with scores, contributions and raw values | `exports.py` (`sites_csv`) | no |
| `outputs/rwh_sites.geojson` | 25 features | Same, as points | `exports.py` (`sites_geojson`) | no |
| `outputs/consensus_algorithms.csv` | 35 | Consensus sites across the 4 algorithms | `consensus.py --write` | no |
| `outputs/consensus_scenarios.csv` | 61 | Consensus sites across the 5 scenarios | `consensus.py --write` | no |
| `outputs/paper/top5_per_algorithm.csv` | 20 | Top five sites per variant with raw values (paper Table B4) | `tools/paper_figures.py:116` | yes |
| `outputs/paper/correlation_matrix.csv` | 6 | Spearman and Pearson between variants (Table 10) | `:148` | yes |
| `outputs/paper/class_areas_per_algorithm.csv` | 4 | Class shares per variant (Table 8) | `:170` | yes |
| `outputs/paper/transition_matrix.csv` | 9 | WLC → TOPSIS class transitions (Table 9) | `:212` | yes |
| `outputs/paper/score_histograms_wlc_topsis.csv` | 38 | Score histograms (Fig. A6) | `:236` | yes |
| `outputs/paper/score_histograms_step_ramp.csv` | 40 | Step vs ramp histograms (Fig. A3) | `:324` | yes |
| `outputs/paper/dispersion_all_cells.csv` | 6 | Criterion dispersion, all cells | `:384` | yes |
| `outputs/paper/dispersion_high_zone.csv` | 6 | Weighted dispersion in the High zone (Table 19) | `:385` | yes |
| `outputs/paper/dispersion_top25.csv` | 6 | Criterion range across the 25 sites | `:386` | yes |
| `outputs/paper/consensus_unanimous.csv` | 15 | Sites selected by all 4 variants (Table 16) | `:419` | yes |
| `outputs/paper/scenario_top_sites.csv` | 5 | Top site per scenario (Table 14) | `:460` | yes |
| `outputs/paper/chirps_annual_means.csv` | 11 | CHIRPS district mean per year 2014–2024 (§3.3) | `:521` | yes |
| `outputs/paper/class_areas.csv` | 15 | Area by land-cover and soil class with scores (Table 7) | `:553` | yes |
| `outputs/paper/criterion_correlations.csv` | 21 | Pairwise criterion correlations (Table 11, Fig. A10) | `:744` | yes |
| `outputs/paper/rainfall_scoring_comparison.csv` | 26 | Percentile vs fixed-band rainfall (Table 12) | `:868` | yes |
| `outputs/paper/disagreement_spatial_structure.csv` | 10 | Disagreement by class and distance to boundary (Fig. A7) | `:960` | yes |
| `outputs/paper/threshold_artefact_test.csv` | 7 | Matched-cutoff test (§5.4) | `:1043` | yes |
| `outputs/validation/filter_ledger.csv` | 9 | MGNREGA filter steps (Table B1) | `tools/validate_mgnrega.py` | yes |
| `outputs/validation/presences_final.gpkg` | 3,119 features | Presence set | `tools/validate_mgnrega.py` | yes |
| `outputs/validation/validation_points.csv` | 262,380 | Per-point scores | `tools/validate_mgnrega.py` | no |
| `outputs/validation/validation_criteria.csv` | 13,119 | Per-point criteria | `tools/validate_mgnrega.py` | no |
| `outputs/validation/VALIDATION_NUMBERS.txt` | 120 lines | All agreement numbers (Tables 20, B2, B3) | `tools/validate_mgnrega.py` | yes |
| `outputs/validation/validation_summary.json` | 249 lines | Summary | `tools/validate_mgnrega.py` | yes |
| `data/interim/mgnrega_all.parquet` | 82,289 | All MGNREGA records, observer names dropped | `tools/inspect_mgnrega.py` | yes |

The paper-table mapping in the "Shows" column comes from the CSV names and the `section_N`
headers of `tools/paper_figures.py`, checked against the paper's table captions.

## Rasters

| File | Content | Made by |
|---|---|---|
| `outputs/rwh_suitability.tif` | Suitability 0–1, 422 × 450, EPSG:4326, provenance tags | `exports.py` |
| `outputs/rwh_suitability_classified.tif` | Classes 1/2/3 | `exports.py` |
| `outputs/drainage_density.tif`, `curve_number.tif`, `runoff_depth.tif`, `runoff_coefficient.tif` | Derived hydrology | `derived_maps.py` (lines 225–235) |
| `data/rainfall.tif` | Mean annual rainfall 2014–2024 | `build_rainfall.py` |

All rasters in `outputs/` and `data/` are git-ignored.
