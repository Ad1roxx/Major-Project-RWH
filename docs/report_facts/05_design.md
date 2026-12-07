# 05: Design (for the SDD)

## Architecture: module dependencies

- **Source:** an AST scan of every tracked `.py` file, keeping imports of the project's
  own modules. `utils/x` means `utils/x.py`.
- **JavaScript:** `utils/map_panels.js` and `utils/data_layers.js` aren't imported.
  `utils/map_renderer.py` and `utils/data_layers.py` read them and inline them into the
  Folium page.

| Module | Imports from this project |
|---|---|
| `ahp.py` | — |
| `algorithms.py` | `ahp`, `criteria`, `gis_analysis`, `sensitivity` |
| `app.py` | `ahp`, `algorithms`, `criteria`, `gis_analysis`, `utils/labels`, `utils/ui` |
| `build_rainfall.py` | — |
| `consensus.py` | `ahp`, `algorithms`, `gis_analysis` |
| `criteria.py` | — |
| `derived_maps.py` | `criteria`, `gis_analysis` |
| `exports.py` | `criteria`, `gis_analysis` |
| `gis_analysis.py` | `ahp`, `criteria` |
| `sensitivity.py` | `ahp`, `gis_analysis` |
| `setup_data.py` | — |
| `tools/ahp_audit.py` | `ahp`, `gis_analysis`, `sensitivity` |
| `tools/build_figure_data.py` | — |
| `tools/build_structure_layer.py` | — |
| `tools/inspect.py` | — |
| `tools/inspect_mgnrega.py` | — |
| `tools/inspect_mgnrega_2.py` | `gis_analysis` |
| `tools/make_figures.py` | `ahp`, `algorithms`, `consensus`, `criteria`, `gis_analysis`, `sensitivity`, `tools/paper_figures` |
| `tools/paper_figures.py` | `ahp`, `algorithms`, `build_rainfall`, `consensus`, `criteria`, `gis_analysis`, `sensitivity` |
| `tools/prep_map_layers.py` | `ahp`, `algorithms`, `gis_analysis` |
| `tools/pull_mgnrega.py` | — |
| `tools/qgis_figures.py` | — |
| `tools/smoke_test.py` | `ahp`, `algorithms`, `criteria`, `gis_analysis`, `sensitivity` |
| `tools/validate_mgnrega.py` | `ahp`, `algorithms`, `gis_analysis` |
| `utils/__init__.py` | — |
| `utils/data_layers.py` | `criteria`, `derived_maps` |
| `utils/labels.py` | — |
| `utils/map_renderer.py` | `utils/data_layers`, `utils/labels`, `utils/structures` |
| `utils/structures.py` | — |
| `utils/ui.py` | `ahp`, `algorithms`, `gis_analysis`, `utils/labels`, `utils/structures` |
| `validation.py` | `ahp`, `algorithms`, `gis_analysis` |
| `views/agreement.py` | `ahp`, `algorithms`, `utils/structures`, `utils/ui` |
| `views/map.py` | `ahp`, `algorithms`, `criteria`, `gis_analysis`, `utils/map_renderer`, `utils/structures`, `utils/ui` |
| `views/method.py` | `ahp`, `algorithms`, `exports`, `utils/labels`, `utils/ui` |
| `views/robustness.py` | `ahp`, `algorithms`, `consensus`, `gis_analysis`, `sensitivity`, `utils/labels`, `utils/ui` |
| `views/sites.py` | `ahp`, `algorithms`, `utils/labels`, `utils/structures`, `utils/ui` |

Third-party top-level imports (import statements across all files): qgis (76), matplotlib (54), rasterio (40), scipy (35), numpy (25), shapely (19), geopandas (16), pandas (15), streamlit (9), folium (8), PIL (4), requests (2), pyproj (2), branca (2), jinja2 (2).

Core modules and the app, as a diagram (tools omitted for readability; their imports are
listed above):

```mermaid
flowchart LR
    app["app"]
    views_map["views/map"]
    views_sites["views/sites"]
    views_robustness["views/robustness"]
    views_agreement["views/agreement"]
    views_method["views/method"]
    utils_ui["utils/ui"]
    utils_map_renderer["utils/map_renderer"]
    utils_data_layers["utils/data_layers"]
    utils_structures["utils/structures"]
    utils_labels["utils/labels"]
    gis_analysis["gis_analysis"]
    criteria["criteria"]
    ahp["ahp"]
    algorithms["algorithms"]
    sensitivity["sensitivity"]
    consensus["consensus"]
    derived_maps["derived_maps"]
    exports["exports"]
    app --> ahp
    app --> algorithms
    app --> criteria
    app --> gis_analysis
    app --> utils_labels
    app --> utils_ui
    views_map --> ahp
    views_map --> algorithms
    views_map --> criteria
    views_map --> gis_analysis
    views_map --> utils_map_renderer
    views_map --> utils_structures
    views_map --> utils_ui
    views_sites --> ahp
    views_sites --> algorithms
    views_sites --> utils_labels
    views_sites --> utils_structures
    views_sites --> utils_ui
    views_robustness --> ahp
    views_robustness --> algorithms
    views_robustness --> consensus
    views_robustness --> gis_analysis
    views_robustness --> sensitivity
    views_robustness --> utils_labels
    views_robustness --> utils_ui
    views_agreement --> ahp
    views_agreement --> algorithms
    views_agreement --> utils_structures
    views_agreement --> utils_ui
    views_method --> ahp
    views_method --> algorithms
    views_method --> exports
    views_method --> utils_labels
    views_method --> utils_ui
    utils_ui --> ahp
    utils_ui --> algorithms
    utils_ui --> gis_analysis
    utils_ui --> utils_labels
    utils_ui --> utils_structures
    utils_map_renderer --> utils_data_layers
    utils_map_renderer --> utils_labels
    utils_map_renderer --> utils_structures
    utils_data_layers --> criteria
    utils_data_layers --> derived_maps
    gis_analysis --> ahp
    gis_analysis --> criteria
    algorithms --> ahp
    algorithms --> criteria
    algorithms --> gis_analysis
    algorithms --> sensitivity
    sensitivity --> ahp
    sensitivity --> gis_analysis
    consensus --> ahp
    consensus --> algorithms
    consensus --> gis_analysis
    derived_maps --> criteria
    derived_maps --> gis_analysis
    exports --> criteria
    exports --> gis_analysis
```

## Modules: purpose and main functions

Purpose is the module docstring's first line. Signatures, line ranges and the first
docstring line are generated from the AST of each file.

### `gis_analysis.py` (1024 lines)

AHP-based weighted overlay analysis for Rainwater Harvesting suitability.

| Lines | Signature | First docstring line |
|---|---|---|
| 36–40 | `def _first_existing_path(*paths: str) -> str \| None` |  |
| 44–49 | `def _import_geopandas()` |  |
| 52–58 | `def _import_rasterio()` |  |
| 61–64 | `def _import_shapely()` |  |
| 71–89 | `def _make_common_grid(bounds, max_grid_size: int)` | Create a fixed analysis grid (shape + transform) based on bounds. |
| 92–102 | `def _pixel_size_km(transform, shape) -> tuple[float, float]` | Return (pixel_height_km, pixel_width_km) for a geographic (EPSG:4326) grid. |
| 105–112 | `def _pixel_area_km2_per_row(transform, shape) -> np.ndarray` | Area in km² of one pixel, per raster row (varies slightly with latitude). |
| 115–144 | `def _load_raster_to_grid(tif_path: str, dst_shape, dst_transform, dst_crs: str='EPSG:4326', band: int=1, resampling: str='bilinear')` | Reproject a raster band onto the fixed analysis grid. |
| 147–162 | `def _rasterize_boundary(boundary_gdf, out_shape, out_transform) -> np.ndarray \| None` | Boolean mask that is True inside the district polygon. |
| 169–207 | `def _distance_transform_chamfer(binary_mask: np.ndarray) -> np.ndarray` | Approximate Euclidean distance transform in PIXEL units (2-pass chamfer). |
| 210–227 | `def _distance_km(source_mask: np.ndarray, dy_km: float, dx_km: float) -> np.ndarray \| None` | Distance from every pixel to the nearest True pixel in `source_mask`, in km. |
| 230–263 | `def _fill_nearest(data: np.ndarray, domain: np.ndarray \| None) -> tuple[np.ndarray, int]` | Fill NoData gaps inside `domain` with the nearest valid value. |
| 266–315 | `def _river_length_grid(rivers_gdf, out_shape, out_transform, segment_m: float=100.0) -> np.ndarray \| None` | Total river length (km) falling inside each analysis cell. |
| 318–330 | `def _drainage_density(length_grid: np.ndarray, dy_km: float, dx_km: float, radius_km: float) -> np.ndarray` | Drainage density in km/km² over a circular moving window. |
| 337–367 | `def _weighted_overlay(raster_dict: dict, weights: dict) -> tuple[np.ndarray, np.ndarray]` | Weighted linear combination, renormalised per pixel over available data. |
| 370–390 | `def _classify_suitability(suitability: np.ndarray) -> np.ndarray` | Classify into 1=Low / 2=Medium / 3=High. |
| 393–426 | `def _area_statistics(classified: np.ndarray, transform, shape) -> dict` | Area (km²) and share (%) of the district in each suitability class. |
| 429–437 | `def class_share_pct(result: dict, klass: str) -> float` | The single source of truth for "x% of the district is <class>". |
| 440–451 | `def area_weighted_ecdf(values: np.ndarray, areas: np.ndarray)` | (sorted values, cumulative % of district area at or below each). |
| 454–465 | `def _percentile_rank(data: np.ndarray) -> np.ndarray` | Map a raster to its within-district percentile rank in [0, 1]. NaN-safe. |
| 468–498 | `def _tiebreak_raster(raw_rasters: dict, settlement_km, drainage_density, shape) -> np.ndarray` | Continuous 0–1 score used only to order candidates that tie on the |
| 501–513 | `def _rank_by_score(locations: list[dict], ranker: np.ndarray) -> list[dict]` | Renumber sites by score descending, regardless of selection order. |
| 516–644 | `def _extract_top_locations(suitability, classified, transform, top_n=10, tiles=(5, 5), rank_values=None)` | Extract top N candidate locations from within high-suitability areas. |
| 659–661 | `def clear_stack_cache() -> None` | Drop the cached criteria stack (call after changing files in data/). |
| 664–850 | `def build_criteria_stack(data_dir: str, max_grid_size: int=DEFAULT_MAX_GRID_SIZE, use_cache: bool=True) -> dict` | Load and score every criterion to 0–1, independent of AHP weights. |
| 857–1001 | `def score_stack(stack: dict, weights: dict, consistency_ratio: float \| None=None, top_n: int=DEFAULT_TOP_N, extract_sites: bool=True, aggregator=None, algorithm: str \| None=None) -> dict` | Combine a criteria stack into a suitability surface using `weights`. |
| 1004–1024 | `def run_ahp_analysis(data_dir: str, max_grid_size: int=DEFAULT_MAX_GRID_SIZE, weights: dict \| None=None, consistency_ratio: float \| None=None, scenario: str \| None=None) -> dict` | Full pipeline: build the criteria stack, then score it. |

### `criteria.py` (485 lines)

Criterion normalisation (reclassification) for RWH suitability analysis.

| Lines | Signature | First docstring line |
|---|---|---|
| 323–337 | `def score_continuous_breaks(data: np.ndarray, breaks) -> np.ndarray` | Score a continuous raster using ordered (upper_bound, score) class breaks. |
| 340–357 | `def score_categorical(data: np.ndarray, table: dict, default: float) -> np.ndarray` | Score a categorical raster via an explicit {class_code: score} lookup. |
| 360–380 | `def score_quantiles(data: np.ndarray, cuts=RAINFALL_QUANTILE_CUTS, scores=RAINFALL_QUANTILE_SCORES) -> np.ndarray` | Score a benefit raster by quantile class within the study area. |
| 383–411 | `def moderate_optimal(distance_km: np.ndarray, peak_lo: float, peak_hi: float, falloff_km: float, score_at_zero: float, floor: float, band_edge: float=0.97) -> np.ndarray` | Moderate-optimal score: best inside [peak_lo, peak_hi]. |
| 414–422 | `def score_ramp(data: np.ndarray, anchors) -> np.ndarray` | Score a continuous raster by linear interpolation between (value, score) |
| 425–442 | `def score_percentile_benefit(data: np.ndarray, floor: float=RAINFALL_FLOOR) -> np.ndarray` | Continuous benefit score from within-district percentile rank. |
| 445–447 | `def score_drainage_density(density_km_per_km2: np.ndarray) -> np.ndarray` | Suitability from drainage density in km/km² (higher is better). |
| 450–452 | `def score_slope(slope_degrees: np.ndarray) -> np.ndarray` | Suitability from slope in degrees (lower is better). |
| 455–464 | `def score_settlement_distance(distance_km: np.ndarray) -> np.ndarray` | Suitability from distance-to-settlement in km. |

### `ahp.py` (158 lines)

Analytic Hierarchy Process (AHP) weighting for RWH suitability analysis.

| Lines | Signature | First docstring line |
|---|---|---|
| 66–154 | `class AHPEngine` |  |
| 75–93 | `def __init__(self)` |  |
| 95–107 | `def calculate_weights(self, matrix=None)` | Return ({criterion: weight}, consistency_ratio). |
| 109–117 | `def _calculate_consistency_ratio(self, weights, matrix=None)` | CR = CI / RI, where CI = (lambda_max - n) / (n - 1). |
| 119–122 | `def is_consistent(self, threshold: float=0.1, matrix=None)` | True when the judgement matrix passes the standard CR < 0.10 test. |
| 124–143 | `def matrix_from_levels(self, levels)` | Build a reciprocal pairwise matrix from an importance ranking. |
| 145–150 | `def matrix_for_scenario(self, name: str)` | Pairwise matrix for a named scenario preset. |
| 152–154 | `def weights_for_scenario(self, name: str)` | ({criterion: weight}, consistency_ratio) for a named scenario. |

### `algorithms.py` (320 lines)

Alternative MCDA engines, so the project reports more than one suitability map.

| Lines | Signature | First docstring line |
|---|---|---|
| 37–60 | `def aggregate_wlc(rasters: dict, weights: dict) -> np.ndarray` | Weighted linear combination: S = Σ wᵢ·rᵢ, weights renormalised per pixel. |
| 63–115 | `def aggregate_topsis(rasters: dict, weights: dict) -> np.ndarray` | TOPSIS closeness coefficient, computed per pixel. |
| 132–166 | `def _to_tfn(matrix: np.ndarray, delta: float=FUZZY_DELTA)` | Convert a crisp pairwise matrix to triangular fuzzy numbers (l, m, u). |
| 169–195 | `def fuzzy_ahp_weights(matrix: np.ndarray, criteria: list[str], delta: float=FUZZY_DELTA) -> dict` | Fuzzy-AHP weights by Buckley's geometric-mean method. |
| 224–237 | `def weights_for_algorithm(name: str, matrix, criteria: list[str])` | ({criterion: weight}, aggregator_fn, weighting_label) for an algorithm. |
| 244–247 | `def _spearman(a: np.ndarray, b: np.ndarray) -> float` | Spearman's rank correlation coefficient between two score surfaces. |
| 250–301 | `def compare_algorithms(stack: dict, matrix, criteria: list[str], baseline: str='AHP + WLC', top_n: int=10, match_km: float=2.0) -> dict` | Run every algorithm on one stack and measure how much they agree. |

### `sensitivity.py` (399 lines)

One-way sensitivity analysis on the AHP weights.

| Lines | Signature | First docstring line |
|---|---|---|
| 39–56 | `def perturb_weights(weights: dict, criterion: str, factor: float) -> dict` | Scale one weight by `factor`, rescaling the others to keep the sum at 1. |
| 59–63 | `def _haversine_km(lon1, lat1, lon2, lat2) -> float` |  |
| 66–84 | `def _match_sites(base: list[dict], other: list[dict], match_km: float)` | Pair baseline sites with perturbed sites by position. |
| 87–143 | `def one_way_sensitivity(stack: dict, base_weights: dict, delta: float=DEFAULT_DELTA, top_n: int=DEFAULT_TOP_N, match_km: float=DEFAULT_MATCH_KM) -> dict` | Vary each weight by ±delta and measure how far the ranking moves. |
| 150–216 | `def map_removal_sensitivity(stack: dict, base_weights: dict, top_n: int=DEFAULT_TOP_N, match_km: float=DEFAULT_MATCH_KM) -> dict` | Drop each criterion layer entirely and measure how far the map moves. |
| 223–277 | `def single_parameter_sensitivity(stack: dict, base_weights: dict) -> dict` | Contribution to the MEAN SCORE, against the assigned weight. |
| 284–349 | `def discrimination_weights(stack: dict, base_weights: dict) -> dict` | How much each criterion drives VARIATION in the composite score. |
| 352–362 | `def summary_sentence(result: dict) -> str` | One line suitable for the report or a slide. |

### `consensus.py` (357 lines)

Which candidate sites survive when the method changes?

| Lines | Signature | First docstring line |
|---|---|---|
| 38–55 | `def variants_by_algorithm(stack: dict, matrix=None, scenario: str \| None=None, top_n: int=DEFAULT_TOP_N) -> dict[str, dict]` | Score the stack with every algorithm, holding the weighting matrix fixed. |
| 58–73 | `def variants_by_scenario(stack: dict, algorithm: str='AHP + WLC', top_n: int=DEFAULT_TOP_N) -> dict[str, dict]` | Score the stack with every scenario, holding the algorithm fixed. |
| 80–84 | `def _haversine_km(lon1, lat1, lon2, lat2) -> float` |  |
| 87–164 | `def consensus_sites(variants: dict[str, dict], match_km: float=DEFAULT_MATCH_KM, top_n: int=DEFAULT_TOP_N) -> list[dict]` | Cluster candidate sites across variants and score them by agreement. |
| 171–182 | `def agreement_raster(variants: dict[str, dict], district_mask=None)` | Per-pixel count of variants that class the pixel as High suitability. |
| 185–201 | `def agreement_stats(count, district_mask, transform, shape) -> dict` | Area and share of the district at each agreement level. |
| 204–235 | `def agreement_png(count, n_variants: int, boundary_gdf, transform, title: str, dpi: int=150) -> bytes` | Agreement map as a PNG, for the report. |
| 238–254 | `def consensus_report(stack: dict, axis: str='algorithms', **kwargs) -> dict` | Full consensus view for one axis: 'algorithms' or 'scenarios'. |
| 257–284 | `def consensus_csv(rep: dict) -> bytes` | Consensus site table as CSV. |
| 287–310 | `def _print_report(rep: dict) -> None` |  |
| 313–336 | `def write_outputs(rep: dict, outdir: str='outputs') -> list[str]` | Write the consensus table and agreement map for one axis. |

### `derived_maps.py` (276 lines)

Produces the two derived hydrological surfaces the project methodology calls

| Lines | Signature | First docstring line |
|---|---|---|
| 113–136 | `def curve_number_grid(lulc: np.ndarray, soil: np.ndarray) -> np.ndarray` | Curve Number from land cover × hydrologic soil group. NaN in, NaN out. |
| 139–153 | `def scs_runoff(rain_mm: np.ndarray \| float, cn: np.ndarray) -> np.ndarray` | SCS-CN runoff depth Q (mm) for storm depth P. |
| 156–168 | `def write_tif(path, array, transform, crs, nodata=-9999.0, tags=None)` |  |
| 171–174 | `def summarise(name, arr, mask, unit)` |  |
| 177–272 | `def main()` |  |

### `exports.py` (249 lines)

Serialise an analysis result to the formats a planner or report actually needs.

| Lines | Signature | First docstring line |
|---|---|---|
| 33–61 | `def _site_records(result: dict) -> list[dict]` | Flatten ranked sites into one row per site, criteria in AHP order. |
| 64–76 | `def _provenance(result: dict) -> dict` |  |
| 79–89 | `def sites_csv(result: dict) -> bytes` | Ranked sites as CSV, with a provenance header block. |
| 92–108 | `def sites_geojson(result: dict) -> bytes` | Ranked sites as GeoJSON points (EPSG:4326). |
| 111–134 | `def suitability_geotiff(result: dict) -> bytes` | Continuous suitability surface as a GeoTIFF, provenance in tags. |
| 137–158 | `def classified_geotiff(result: dict) -> bytes` | Low/Medium/High classification as a GeoTIFF (1/2/3, 0 = outside). |
| 161–217 | `def map_png(result: dict, dpi: int=150) -> bytes` | Static suitability map with boundary, rivers and ranked sites. |
| 229–241 | `def write_all(result: dict, outdir: str='outputs') -> list[str]` | Write every artefact to `outdir`. Returns the paths written. |

### `build_rainfall.py` (229 lines)

Build the mean annual rainfall surface used by the suitability analysis.

| Lines | Signature | First docstring line |
|---|---|---|
| 61–77 | `def discover(source_dir: str, pattern: str, year_range=None)` | Group matching rasters by year. Returns {year: {month\|None: path}}. |
| 80–94 | `def read_window(path: str, bounds) -> tuple[np.ndarray, object, object]` | Read only the district window from a raster; return (data, transform, crs). |
| 97–106 | `def district_mask(boundary_path: str, shape, transform)` | Boolean mask, True inside the district polygon. |
| 109–225 | `def main()` |  |

### `validation.py` (378 lines)

Validate a suitability surface against known rainwater harvesting structures.

| Lines | Signature | First docstring line |
|---|---|---|
| 43–75 | `def roc_auc(positive_scores: np.ndarray, background_scores: np.ndarray) -> float` | ROC-AUC via the Mann-Whitney U statistic. |
| 78–90 | `def sample_raster_at_points(raster: np.ndarray, transform, lons, lats) -> np.ndarray` | Sample a raster at coordinates, returning NaN outside the grid. |
| 93–117 | `def _background_points(district_mask, transform, n_points, positives_rc, exclusion_px, seed=RANDOM_SEED)` | Random in-district cells, excluding a buffer around known positives. |
| 120–189 | `def validate(result: dict, stack: dict, structures_path: str=DEFAULT_STRUCTURES, background_multiplier: int=DEFAULT_BACKGROUND_MULTIPLIER, exclusion_km: float=DEFAULT_EXCLUSION_KM) -> dict` | Validate `result`'s suitability surface against known structures. |
| 196–259 | `def candidate_proximity(result: dict, stack: dict, structures_path: str=DEFAULT_STRUCTURES, n_background: int=500) -> dict` | Are the proposed candidate sites near places people actually built? |
| 262–268 | `def _haversine_km_vec(lon1, lat1, lon2, lat2)` | Distance from one point to an array of points, in km. |
| 275–315 | `def validate_all_algorithms(stack: dict, structures_path: str=DEFAULT_STRUCTURES, matrix=None) -> dict` | Validate every algorithm against the same structures — the only honest |
| 318–328 | `def summary_sentence(v: dict) -> str` |  |
| 331–374 | `def main() -> None` |  |

### `setup_data.py` (116 lines)

Helper script to prepare QGIS data files for the RWH GIS Assistant.

| Lines | Signature | First docstring line |
|---|---|---|
| 19–48 | `def convert_shapefiles_to_geojson()` | Convert any shapefiles in data/ to GeoJSON. |
| 50–73 | `def rename_files()` | Rename files to standard names if they exist. |
| 75–103 | `def check_data_status()` | Print status of data files. |

### `app.py` (393 lines)

Streamlit UI for Rainwater Harvesting Suitability Analysis using AHP.

No top-level functions or classes; the module runs as a script (Streamlit page).

### `views/map.py` (115 lines)

Map page: zone statistics, the suitability map, and its agreement line.

No top-level functions or classes; the module runs as a script (Streamlit page).

### `views/sites.py` (285 lines)

Candidate sites page: site cards for any method and scenario, farmland context,

| Lines | Signature | First docstring line |
|---|---|---|
| 14–32 | `def site_context_html(ctx: dict \| None) -> str` | Water and farmland context for a site's details (farmland scenario). |

### `views/robustness.py` (245 lines)

Robustness page: sensitivity, consensus and algorithm comparison.

No top-level functions or classes; the module runs as a script (Streamlit page).

### `views/agreement.py` (61 lines)

Agreement page: how the map relates to recorded works, with every caveat.

No top-level functions or classes; the module runs as a script (Streamlit page).

### `views/method.py` (96 lines)

Method page: exports, weights, scoring rules, scenarios, data status, notes.

No top-level functions or classes; the module runs as a script (Streamlit page).

### `utils/ui.py` (340 lines)

helpers shared by app.py and the pages in views/.

| Lines | Signature | First docstring line |
|---|---|---|
| 43–45 | `def icon(name: str) -> str` | A Material Symbols glyph, for headings written as raw HTML. |
| 48–50 | `def section(title: str, icon_name: str, suffix: str='') -> None` |  |
| 53–56 | `def muted(text: str, margin_bottom: int=0) -> None` |  |
| 59–63 | `def note_markdown(note: str) -> str` | A pipeline note with Material icons and the human land-cover label. |
| 66–68 | `def show_notes(result: dict) -> None` |  |
| 71–77 | `def fmt_arrow(is_better: bool \| None) -> str` |  |
| 80–84 | `def safe_float(x)` |  |
| 87–96 | `def criterion_sort_key(criterion: str, weights: dict) -> tuple` |  |
| 100–103 | `def data_status() -> list[tuple[str, bool]]` | Each data file's label, and whether it exists. |
| 106–109 | `def status_row(label: str, ok: bool) -> str` |  |
| 113–127 | `def reciprocal_matrix(table) -> np.ndarray` | A pairwise matrix from an editor table: upper triangle kept, lower rebuilt. |
| 130–134 | `def matrix_table(matrix)` | The table the editor shows, rounded as the scoring matrix is built from it. |
| 137–142 | `def cr_message(cr: float, note: str='') -> str` |  |
| 146–166 | `def matrix_dialog(scenario_name: str, current) -> None` |  |
| 169–196 | `def render_scenario_priorities(scenario_name: str, scenario_matrix) -> None` | What the selected scenario prioritises, against the baseline weights. |
| 200–202 | `def active() -> dict` | What the sidebar chose on this run: matrix, weights, CR, scenario, algorithm. |
| 205–216 | `def require_result() -> dict` | The analysis result, or stop the page with its empty state. |
| 219–229 | `def restore_widget(key: str, options: list \| None=None, default=None) -> None` | Streamlit forgets a widget's value on any run that doesn't draw it, so a |
| 232–233 | `def remember_widget(key: str) -> None` |  |
| 237–243 | `def works_enrichment(result: dict) -> dict \| None` | Share of works per class. None without works or a High zone to compare. |
| 246–269 | `def site_contexts(result: dict, scenario: str \| None=None, algorithm: str \| None=None) -> dict` | Farmland scenario: water and farmland context for each candidate site. |
| 273–275 | `def default_matrix(scenario: str) -> np.ndarray` | A scenario's scoring matrix, built exactly as the sidebar builds it. |
| 278–294 | `def combination_result(scenario: str, algorithm: str) -> dict` | Top sites and weights of one method and scenario, without touching the |
| 297–302 | `def baseline_weights() -> dict` | The weights every combination's changes are shown against. |
| 305–320 | `def weights_changes_html(weights: dict, base: dict) -> str` | A combination's weights, largest first, with changes against the baseline. |
| 324–330 | `def setup_note(computed_for: str, stale: bool, button: str) -> None` | Say which setup a stored result belongs to, and warn if that's not current. |
| 333–334 | `def matrix_is_edited() -> bool` |  |
| 337–340 | `def scenario_label() -> str` | The sidebar's scenario, marked if its matrix has been edited. |

### `utils/map_renderer.py` (837 lines)

Renders an interactive Folium map from the AHP suitability analysis result.

| Lines | Signature | First docstring line |
|---|---|---|
| 37–47 | `def _criterion_sort_key(criterion: str, weights: dict) -> tuple` | Sort by AHP priority (higher weight first), then by stable fallback order. |
| 50–62 | `def _format_criteria_scores(scores: dict, weights: dict \| None=None) -> list[tuple[str, float]]` | Return (criterion, score0to1) ordered by priority (AHP weights). |
| 65–70 | `def _gdf_to_geojson_str(gdf)` | Safely convert GeoDataFrame to GeoJSON string. |
| 181–194 | `class _MapPanels` | Injects utils/map_panels.js: collapsible panels and popup clearance. |
| 188–194 | `def __init__(self, map_name: str)` |  |
| 197–212 | `class _DataLayerControls` | Injects utils/data_layers.js after the map and its layers exist. |
| 204–212 | `def __init__(self, map_name: str, payload: dict)` |  |
| 227–232 | `def _haversine_km(lat1, lon1, lat2, lon2)` |  |
| 235–280 | `def _add_algorithm_sites(m, algorithm_sites: dict) -> list[str]` | One toggleable overlay per algorithm; returns the names drawn. |
| 325–364 | `def _add_water_works(m, works: list[dict], zones: list) -> int` | All in-district WC/WH geotags, clustered, off by default. |
| 367–402 | `def _add_confirmed(m, confirmed: list[dict], zones: list) -> int` | Photo-confirmed structures; strict ones show their photo. |
| 405–461 | `def _add_site_overlaps(m, result: dict, algorithm_sites: dict \| None, works: list[dict], confirmed: list[dict]) -> int` | A gold star on every candidate site with an existing work inside its circle. |
| 464–486 | `def _context_html(ctx: dict \| None) -> str` | Water and farmland block for a candidate-site popup (farmland scenario). |
| 489–837 | `def render_map(result: dict, stack: dict \| None=None, algorithm_sites: dict \| None=None, water_works: list \| None=None, confirmed_structures: list \| None=None, site_context: dict \| None=None) -> str` | Build and return Folium map HTML string. |

### `utils/data_layers.py` (539 lines)

Colour-coded data layers for the browser map.

| Lines | Signature | First docstring line |
|---|---|---|
| 107–113 | `def _grid_bounds(transform, shape)` | (south, west, north, east) of the analysis grid. |
| 116–129 | `def _mercator_rows(transform, shape) -> np.ndarray` | Source row for each output row of a Mercator-spaced image. |
| 136–137 | `def _valid(arr, mask)` |  |
| 140–156 | `def _index_ramp(arr, mask, cmap, norm, alpha_ramp=None)` | Palette image of a continuous layer: index 0 is transparent (outside the |
| 159–171 | `def _index_classes(arr, mask, colors)` |  |
| 174–185 | `def _png_uri(image, rows)` | Encode (index array, RGBA palette) as a palette PNG with per-entry |
| 188–190 | `def _ramp_colors(cmap, n=11)` |  |
| 193–194 | `def _fmt(v, dp)` |  |
| 197–210 | `def _ramp_legend(title, unit, source, cmap, norm, ticks, dp, note=None, marks=None)` | Legend spec for a continuous layer. `marks` adds labelled lines. |
| 213–225 | `def _class_legend(title, source, codes_present, colors, labels, scores, note=None)` |  |
| 228–229 | `def _nice_ticks(vmin, vmax, n=5)` |  |
| 240–246 | `def _quantise(arr, mask, scale, dtype)` |  |
| 249–260 | `def _pack(fields)` | fields: list of (key, uint array, scale). uint16 first for alignment. |
| 267–275 | `def _hydrology(stack, mask)` | Curve Number and runoff on the analysis grid, as derived_maps.py does. |
| 278–497 | `def _build_static(stack) -> dict` | Everything that does not depend on the weights; cached per stack. |
| 500–534 | `def build_payload(stack, result) -> dict \| None` | Layer images, legends and readout data for one rendered map. |
| 537–539 | `def payload_json(payload) -> str` | JSON safe to embed inside a <script> block. |

### `utils/structures.py` (217 lines)

existing MGNREGA water works for the browser map.

| Lines | Signature | First docstring line |
|---|---|---|
| 41–51 | `def load_water_works() -> list[dict]` | In-district WC/WH geotags: lat, lon, category, stage, photo URL. |
| 55–72 | `def load_confirmed() -> list[dict]` | Photo-confirmed structures; strict ones carry a base64 thumbnail. |
| 75–89 | `def zone_of_points(points: list[dict], result: dict) -> list[int \| None]` | Suitability class (1 Low, 2 Medium, 3 High) of the cell under each point. |
| 92–105 | `def enrichment(points: list[dict], zones: list[int \| None], result: dict) -> dict \| None` | Share of points in each class against that class's share of the district. |
| 108–112 | `def _haversine_km(lat1, lon1, lat2, lon2)` |  |
| 115–123 | `def nearest(site: dict, points: list[dict]) -> tuple[float, dict] \| None` | The point nearest a site, as (distance_km, point). |
| 133–138 | `def _rivers_metric(rivers_gdf)` |  |
| 141–195 | `def site_context(site: dict, stack: dict, works: list[dict], confirmed: list[dict]) -> dict` | Distances to existing water features, and the farmland around a site. |
| 198–206 | `def works_links_html(ctx: dict, link_class: str='', separator: str=', ') -> str` | The nearest unverified works, each linked to its Bhuvan photo. |
| 209–217 | `def nearby(site: dict, points: list[dict], km: float=OVERLAP_KM) -> list[tuple[float, dict]]` | Points within `km` of a site, nearest first, as (distance_km, point). |

### `utils/labels.py` (19 lines)

display names for the six criteria.

| Lines | Signature | First docstring line |
|---|---|---|
| 18–19 | `def criterion_label(key: str) -> str` |  |

### `tools/ahp_audit.py` (265 lines)

Retrospective audit of the AHP pairwise comparison matrix.

| Lines | Signature | First docstring line |
|---|---|---|
| 62–64 | `def _fmt(v: float) -> str` | Saaty value as a human reads it: 3, or 1/3. |
| 67–68 | `def _ladder_index(value: float) -> int` |  |
| 71–74 | `def _upper_pairs(n: int)` |  |
| 77–107 | `def part_a() -> None` | Per-judgement consistency diagnostic. |
| 110–162 | `def part_b() -> None` | Move each judgement one step in each direction along the Saaty ladder. |
| 165–241 | `def part_c(draws: int, sample: int, data_dir: str) -> None` | Monte Carlo over the space of matrices encoding the same ordering. |
| 244–261 | `def main() -> None` |  |

### `tools/build_figure_data.py` (50 lines)

Rebuild every figure and write review_pack/FIGURE_DATA.md from the same run.

| Lines | Signature | First docstring line |
|---|---|---|
| 24–46 | `def main()` |  |

### `tools/build_structure_layer.py` (78 lines)

Builds the photo-confirmed structure set the browser map shows.

| Lines | Signature | First docstring line |
|---|---|---|
| 34–37 | `def _labels(name)` |  |
| 40–74 | `def main()` |  |

### `tools/inspect.py` (232 lines)

Profile a data file without dumping it.

| Lines | Signature | First docstring line |
|---|---|---|
| 37–38 | `def _hr(title: str) -> None` |  |
| 41–46 | `def _fmt_bytes(n: int) -> str` |  |
| 49–61 | `def _column_table(df, cols=None) -> None` | Print columns with dtype and null count, truncating long lists. |
| 64–73 | `def _describe_numeric(df, cols=None) -> None` |  |
| 76–98 | `def inspect_vector(path: str, rows: int, cols) -> None` |  |
| 101–165 | `def inspect_raster(path: str, rows: int, cols) -> None` |  |
| 168–197 | `def inspect_tabular(path: str, rows: int, cols) -> None` |  |
| 208–228 | `def main() -> None` |  |

### `tools/inspect_mgnrega.py` (373 lines)

Read the raw MGNREGA geotag pulls, write one inspection table and a report.

| Lines | Signature | First docstring line |
|---|---|---|
| 51–52 | `def _in(v, rng)` |  |
| 55–59 | `def _f(x)` |  |
| 62–81 | `def load()` |  |
| 84–141 | `def derive(df: pd.DataFrame)` |  |
| 144–156 | `def md_table(df, index=True)` | Plain markdown table; no tabulate dependency. |
| 159–369 | `def main()` |  |

### `tools/inspect_mgnrega_2.py` (263 lines)

Follow-up inspection of data/interim/mgnrega_all.parquet. Still no filtering

| Lines | Signature | First docstring line |
|---|---|---|
| 42–52 | `def md(df, index=False)` |  |
| 55–65 | `def stratified(pool, n, seed)` | n records, split across stages in proportion to the pool (largest remainder). |
| 69–112 | `def photo_audit(df, download: bool, R)` |  |
| 116–121 | `def _maxpair_m(lat, lon)` |  |
| 124–161 | `def spread(df, R)` |  |
| 165–183 | `def fy_spike(df, R)` |  |
| 187–237 | `def outside(df, R)` |  |
| 240–259 | `def main()` |  |

### `tools/make_figures.py` (3821 lines)

Publication figures for the research paper, as PNG at 300 dpi.

| Lines | Signature | First docstring line |
|---|---|---|
| 140–153 | `def _r(x, dp)` | Round half-up, once, for every formatter in this module. |
| 156–158 | `def _fx(x, dp=2, sign=False) -> str` | A fixed-point number, half-up, with a true minus sign. |
| 161–163 | `def _mn(x, fmt='+.3f') -> str` | Format a number with a true minus sign (U+2212), not hyphen-minus. |
| 166–188 | `def _pp(x, dp=3) -> str` | A percentage-point value, formatted the same way everywhere. |
| 244–273 | `def _setup_style() -> None` | One typographic system for every figure. No matplotlib defaults. |
| 276–290 | `def _panel_letters(axes, offset=(-0.02, 1.06), skip=()) -> None` | Stamp (a), (b), (c) … on a multi-panel figure. |
| 293–310 | `def _save(fig, number: int, slug: str, dpi: int=DPI) -> None` | PNG only, at 300 dpi. |
| 313–361 | `def _bar_label_problems(fig, tol=0.02)` | A number drawn ON a bar that is not that bar's own length. |
| 364–382 | `def _baked_caption_problems(fig)` | Figure-level prose baked into the image. |
| 385–427 | `def _annotation_palette_problems(fig)` | An annotation coloured to match a series it does not name. |
| 430–487 | `def _legend_palette_problems(fig)` | Legend entries drawn in a colour that already means something else. |
| 490–633 | `def _text_problems(fig, pad=0.015, overlap_frac=0.03)` | Text that reaches the image edge, and text that collides with text. |
| 636–778 | `def _artist_under(fig, bb, text_colour='black', cover=0.18, rend=None)` | Name of a drawn artist whose ink falls inside this text's box, or None. |
| 781–798 | `def _readable(text_colour, patch_colour, min_contrast=0.4)` | Would text of this colour read against this fill? |
| 801–872 | `def _ciede2000(c1, c2)` | Perceptual distance between two colours, CIEDE2000 on sRGB D65. |
| 875–921 | `def _assert_palette(min_delta_e=10.0)` | No two semantic colours may be confusable, not merely unequal. |
| 924–948 | `def _assert_series_colours(colours, where, min_delta_e=10.0)` | A colormap-sampled series must not imitate a semantic colour. |
| 951–958 | `def _edges_include(edges, points, where)` | Histogram bin edges must include each class breakpoint. |
| 961–964 | `def _extent(transform, shape)` |  |
| 967–990 | `def _clear_corner(mask, frac_w=0.3, frac_h=0.16)` | Which frame corner is emptiest, as (x_frac, y_frac) in axes coordinates. |
| 993–1019 | `def _add_scalebar(ax, extent, km=25, y_frac=0.055, x_frac=0.06, _via_helper=False) -> None` | Scale bar in kilometres on a geographic (degree) axis. |
| 1022–1029 | `def _add_north(ax, extent, x_frac=0.94, y_frac=0.86) -> None` |  |
| 1032–1045 | `def _place_furniture(ax, ctx, km=20) -> None` | Scale bar and north arrow in whichever frame corner is emptiest. |
| 1048–1064 | `def _category_axis(ax, codes, labels, axis='x', rotation=0, fontsize=7) -> None` | Ticks at the classes that are actually present, labelled by name. |
| 1067–1082 | `def _graticule(ax, extent, step=0.5) -> None` | Round graticule values with degree symbols. |
| 1085–1097 | `def _outer_graticule(axes, extent) -> None` | Graticule for small multiples: lines on every panel, degree labels on |
| 1100–1123 | `def _map(ax, arr, extent, boundary=None, cmap='viridis', norm=None, vmin=None, vmax=None, title=None, furniture=False, grat=True)` |  |
| 1130–1183 | `class Ctx` | Everything the figures need, computed once. |
| 1133–1147 | `def __init__(self, data_dir='data')` |  |
| 1150–1158 | `def algos(self)` |  |
| 1161–1175 | `def scenarios(self)` | Every preset scenario's weights, CR and class shares, computed once. |
| 1177–1179 | `def inside(self, arr)` | Array masked to the district, NaN outside — for imshow. |
| 1181–1183 | `def vals(self, arr)` | 1-D in-district values, NaN dropped — for statistics. |
| 1190–1352 | `def fig_02(ctx)` |  |
| 1359–1524 | `def fig_05(ctx)` |  |
| 1531–1592 | `def fig_06(ctx)` |  |
| 1599–1745 | `def fig_08(ctx)` | Did step classes create the tied plateau, or did the soil legend? |
| 1752–1924 | `def fig_09(ctx)` |  |
| 1932–2006 | `def fig_10(ctx)` |  |
| 2013–2064 | `def _cutoff_schemes(ctx)` | Class shares under the four cutoff schemes a GIS analyst would consider. |
| 2067–2076 | `def _factorial(ctx, klass='High')` |  |
| 2079–2089 | `def _main_effects(ctx, klass='High')` | Aggregation, weighting and interaction effects on one class share. |
| 2092–2143 | `def fig_11(ctx)` |  |
| 2146–2155 | `def agg_km2(ctx)` | The aggregation main effect expressed as area, for the caption. |
| 2158–2375 | `def fig_12(ctx)` | Every analyst decision that moves the answer, on two class shares. |
| 2380–2626 | `def fig_13(ctx)` | Where the two aggregation rules put their mass, and what moves between |
| 2633–2746 | `def fig_14(ctx)` | Where the two aggregation rules actually rank cells differently. |
| 2753–2827 | `def fig_15(ctx)` | The five preset weightings and what each does to the High class. |
| 2834–2929 | `def fig_16(ctx)` | How much land is classed High no matter what you change. |
| 2936–3053 | `def fig_17(ctx)` | Three complementary views of weight sensitivity. |
| 3060–3195 | `def fig_18(ctx)` | Two different questions that have both been called "effective weight". |
| 3202–3315 | `def fig_19(ctx)` | Are the criteria measuring the same thing twice? |
| 3322–3596 | `def fig_21(ctx)` | Is the WLC/TOPSIS disagreement re-ranking, or where the cutoffs fall? |
| 3603–3716 | `def fig_22(ctx)` |  |
| 3723–3766 | `class _StepHelper` | Rebuilds the deleted step-class scoring. See paper_figures.py §8 for the |
| 3736–3742 | `def settlement(km)` |  |
| 3745–3766 | `def surface(cls, ctx, soil_table=None)` | The reconstructed step-class surface. |
| 3769–3770 | `class tools_step_helper` |  |
| 3791–3817 | `def main() -> None` |  |

### `tools/paper_figures.py` (1080 lines)

Every number and figure dataset cited in the research paper, reproducible from

| Lines | Signature | First docstring line |
|---|---|---|
| 62–69 | `def _context(data_dir: str='data')` | Criteria stack, district mask, baseline weights and per-cell area grid. |
| 72–78 | `def _score_all_algorithms(stack)` | One scored result per algorithm, all on the same criteria stack. |
| 81–90 | `def _emit_csv(csv_dir: str \| None, name: str, header: str, rows) -> None` |  |
| 97–118 | `def section_2(ctx, csv_dir=None)` |  |
| 125–148 | `def section_3(ctx, csv_dir=None)` |  |
| 155–171 | `def section_4(ctx, csv_dir=None)` |  |
| 178–212 | `def section_6(ctx, csv_dir=None)` |  |
| 219–237 | `def section_7(ctx, csv_dir=None)` |  |
| 267–274 | `def _step_settlement(distance_km: np.ndarray) -> np.ndarray` | Pre-2026-08-08 settlement curve: a FLAT 1.00 plateau across 1-5 km. |
| 277–325 | `def section_8(ctx, csv_dir=None)` |  |
| 332–386 | `def section_9(ctx, csv_dir=None)` |  |
| 393–420 | `def section_10(ctx, csv_dir=None)` |  |
| 427–460 | `def section_11(ctx, csv_dir=None)` |  |
| 467–521 | `def section_12(ctx=None, csv_dir=None, data_dir='data')` |  |
| 528–553 | `def section_13(ctx, csv_dir=None)` |  |
| 560–575 | `def section_14(ctx, csv_dir=None)` |  |
| 582–603 | `def section_16(ctx, csv_dir=None)` |  |
| 613–623 | `def _tie_probability(values: np.ndarray) -> float` | Probability that two randomly drawn cells share a value. |
| 626–640 | `def _corr_pairs(rasters, sel, names)` | Spearman and Pearson for every unordered pair, over the selected cells. |
| 643–745 | `def section_17(ctx, csv_dir=None)` |  |
| 773–869 | `def section_18(ctx, csv_dir=None)` |  |
| 881–961 | `def section_19(ctx, csv_dir=None)` |  |
| 976–1043 | `def section_20(ctx, csv_dir=None)` |  |
| 1054–1076 | `def main() -> None` |  |

### `tools/prep_map_layers.py` (242 lines)

Prepares the small vector inputs for the QGIS figures (tools/qgis_figures.py).

| Lines | Signature | First docstring line |
|---|---|---|
| 35–36 | `def _p(*a)` |  |
| 39–102 | `def main()` |  |
| 112–139 | `def _cn_classes()` |  |
| 142–237 | `def _fig04_layers()` | Rasters for the illustrated Figure 4, from the live model (baseline). |

### `tools/pull_mgnrega.py` (188 lines)

Pull MGNREGA accepted geotags for Chandrapur district from Bhuvan Bhugram and

| Lines | Signature | First docstring line |
|---|---|---|
| 52–65 | `def read_dropdowns()` |  |
| 68–75 | `def form(stage: str, block: str, today: str) -> dict` |  |
| 78–81 | `def curl_for(data: dict) -> str` |  |
| 84–90 | `def row_count(path: str)` |  |
| 93–126 | `def fetch(data: dict, path: str, log: list, label: str)` |  |
| 129–157 | `def write_provenance(log: list, cats: list, today: str)` |  |
| 160–184 | `def main()` |  |

### `tools/qgis_figures.py` (1330 lines)

QGIS print-layout figures (the map figures in docs/FIGURE_SPECS.md).

| Lines | Signature | First docstring line |
|---|---|---|
| 55–56 | `def _path(*p)` |  |
| 59–67 | `def _load_house_font()` | Register matplotlib's DejaVu Sans so the maps match the generated set. |
| 70–84 | `def _text(size, bold=False, buffer_mm=0.0, colour='#000000')` |  |
| 87–94 | `def _label(layout, text, x, y, w, h, size=8, bold=False)` |  |
| 98–121 | `def _export_checked(layout, png, checks)` | Export at 300 dpi, then fail unless every listed feature got a placed label. |
| 124–132 | `def _north_arrow(layout, x, y)` | The plain arrow-and-N of make_figures._add_north. |
| 135–164 | `def _layers(project)` |  |
| 167–199 | `def _label_sites(sites, project, box)` | Rank labels; sites near the inset box put their label on the far side. |
| 202–219 | `def _separation_circle(project, sites)` | The 5 km separation circle around rank 1, saved so the .qgz can reopen it. |
| 223–348 | `def fig07()` |  |
| 357–362 | `def _vec(project, path, name)` |  |
| 365–368 | `def _style_fill(lyr, fill, outline, width, style='solid')` |  |
| 371–380 | `def _map_item(layout, crs, layers, x, y, w, h, extent, frame=True)` |  |
| 383–397 | `def _scalebar(layout, m, units, segs, x, y)` |  |
| 400–418 | `def _graticule(m, interval)` |  |
| 421–426 | `def _overview(parent, child)` |  |
| 429–445 | `def _labels(lyr, field, size, colour='#222222', italic=False, placement=None, priority=5)` |  |
| 449–587 | `def fig01()` |  |
| 598–603 | `def _drop_band_entry(legend, node)` | Hide the raster's "Band 1 (Gray)" legend entry, keeping its classes or ramp. |
| 606–625 | `def _legend_for(layout, m, lyr, x, y, size=5.8, sym_w=4.2, sym_h=2.6, horizontal_ramp=False)` |  |
| 628–716 | `def fig_hydrology()` |  |
| 725–733 | `def _new_layout(name, height)` |  |
| 736–753 | `def _box(layout, x, y, w, h, text, size=6.2, bold=False, fill='#ffffff', dashed=False, halign=4, radius=1.2)` |  |
| 756–768 | `def _arrow(layout, *pts, dashed=False)` |  |
| 771–775 | `def _line(layout, *pts)` |  |
| 778–783 | `def _save_diagram(project, layout, stem)` |  |
| 786–868 | `def fig03()` | Preprocessing chain: seven sources -> common grid -> six scored criteria. |
| 871–916 | `def fig04_boxes()` | The original box diagram, kept for a supplement; Fig 4 is now illustrated. |
| 926–941 | `def _ramp_layer(project, path, name, ramp_name, lo=None, hi=None)` |  |
| 944–951 | `def _grey_classes(project, path, name)` |  |
| 954–960 | `def _class_layer(project, path, name)` |  |
| 963–976 | `def _bar(layout, x, y, w, h, parts)` | A stacked horizontal bar: parts = [(fraction, colour)]. |
| 979–981 | `def _band(layout, y, h, title)` |  |
| 984–1206 | `def fig04()` | Illustrated research framework, built from the project's own outputs. |
| 1209–1236 | `def fig20()` | Model to field: where this study stops and practice begins. |
| 1239–1320 | `def fig_val_map()` | Retained MGNREGA water works over the baseline classified surface. |

### `tools/smoke_test.py` (507 lines)

End-to-end smoke test for the Streamlit app.

| Lines | Signature | First docstring line |
|---|---|---|
| 35–42 | `def check(app_test, step: str) -> bool` |  |
| 45–49 | `def high_pct(app_test) -> str` |  |
| 52–244 | `def main() -> int` |  |
| 247–271 | `def check_notes_follow_view(at) -> list` | The TOPSIS note and the paper's 1.93x sentence each show only where they apply. |
| 274–306 | `def check_site_combinations(at) -> list` | The first card of every picker combination, against the same combination |
| 309–361 | `def check_class_shares() -> list` | Every path that reports a class share must agree with class_share_pct. |
| 365–424 | `def check_no_rounded_inputs() -> list` | No derived effect may be computed by differencing a rounded share. |
| 428–502 | `def check_transition_partition() -> list` | A class-transition decomposition must partition cells, not net totals. |

### `tools/validate_mgnrega.py` (652 lines)

Validation of the suitability surfaces against MGNREGA water works.

| Lines | Signature | First docstring line |
|---|---|---|
| 52–53 | `def _rng()` |  |
| 57–63 | `def auc(pos, neg)` | ROC AUC as P(score_presence > score_background), ties counted half. |
| 66–68 | `def boot_indices(n1, n0, rng)` | N_BOOT paired resamples: presences and background resampled separately. |
| 71–73 | `def auc_ci(pos, neg, idx)` |  |
| 76–94 | `def delong(pos_a, neg_a, pos_b, neg_b)` | DeLong test for two correlated AUCs on the same points (two-sided p). |
| 97–108 | `def pr_auc(pos, neg)` | Average precision (step-wise area under the precision-recall curve). |
| 111–119 | `def roc_curve(pos, neg)` |  |
| 122–127 | `def kappa(a, b)` |  |
| 130–146 | `def boyce(pres_scores, all_scores, frac=0.1, steps=101)` | Continuous Boyce index (Hirzel et al. 2006): moving window of width |
| 150–162 | `def build_surfaces(stack)` |  |
| 165–172 | `def no_settlement(stack, s)` | The same method with settlement proximity removed, the other five weights |
| 176–564 | `def main()` |  |
| 568–648 | `def _figures(surf, baseline, pres, pr, pc, bg_r, bg_c, results, gains, ex)` |  |

### `utils/map_panels.js` and `utils/data_layers.js`

Browser scripts inlined into the Folium page: collapsible panels, popup clearance, view and layer save/restore, site focus marker (`map_panels.js`); click-to-read values and data-layer drawing (`data_layers.js`). Read by `utils/map_renderer.py` and `utils/data_layers.py`.


## Data flow

```mermaid
flowchart TD
    subgraph RAW["Raw inputs (data/)"]
        B[boundary.geojson]
        RV[rivers.geojson]
        CH["chirps-v3.0.2014–2024.tif"]
        SL[slope.tif]
        SO[soil_texture.tif]
        LU[lulc.tif]
        PO[population.tif]
    end
    CH -->|build_rainfall.py: window read, ≤ −100 → NoData, 11-year mean| RF[rainfall.tif]
    B --> G["_make_common_grid 450×422<br/>_rasterize_boundary → district_mask"]
    G --> LOAD["_load_raster_to_grid<br/>bilinear: slope, rainfall, population<br/>nearest: soil, lulc"]
    RF --> LOAD
    SL --> LOAD
    SO --> LOAD
    LU --> LOAD
    PO --> LOAD
    LOAD --> FILL["_fill_nearest (gaps inside the district)"]
    FILL --> SCORE["criteria.py scoring<br/>score_slope · score_percentile_benefit · score_categorical ×2"]
    FILL -->|population ≥ 400/km²| DIST["_distance_km (EDT, km)<br/>→ score_settlement_distance"]
    RV --> RLEN["_river_length_grid (100 m segments)<br/>→ _drainage_density (2.5 km window)<br/>→ score_drainage_density"]
    SCORE --> STACK[("Cached criteria stack<br/>_STACK_CACHE[(data_dir, 450)]")]
    DIST --> STACK
    RLEN --> STACK
    W["ahp.py / algorithms.py<br/>weights + CR + aggregator"] --> SS
    STACK --> SS["score_stack"]
    SS --> AGG["aggregate: WLC (_weighted_overlay / aggregate_wlc)<br/>or TOPSIS (aggregate_topsis)<br/>80% coverage gate"]
    AGG --> CLS["_classify_suitability (0.65 / 0.85)<br/>_area_statistics (area-weighted)"]
    CLS --> SITES["_extract_top_locations<br/>5×5 tiles + global maxima, 5 km separation<br/>→ _rank_by_score, per-site details"]
    SITES --> RES[("result dict")]
    RES --> EXP["exports.py → CSV · GeoJSON · GeoTIFF · PNG"]
    RES --> MAP["utils/map_renderer.render_map → Folium HTML"]
    RES --> UI["views/*.py (Streamlit pages)"]
    STACK --> ROB["sensitivity.py · algorithms.compare_algorithms · consensus.py<br/>(many score_stack calls on one stack)"]
    STACK --> VAL["tools/validate_mgnrega.py · tools/paper_figures.py · tools/make_figures.py"]
```

## Configuration: every threshold, breakpoint and table

`criteria.py` is the one module holding scoring constants. Generated from its AST, with
line numbers:

| Constant | Value | Line |
|---|---|---|
| `SLOPE_RAMP_DEG` | `((0.0, 1.0), (1.0, 0.95), (3.0, 0.85), (5.0, 0.68), (10.0, 0.42), (15.0, 0.2), (25.0, 0.08), (90.0, 0.05))` | `criteria.py:60` |
| `SOIL_TEXTURE_SCORES` | `{1: 0.25, 2: 0.3, 3: 0.4, 4: 0.6, 5: 0.55, 6: 0.8, 7: 1.0, 8: 0.95, 9: 0.85, 10: 0.6, 11: 0.7, 12: 0.55}` | `criteria.py:105` |
| `SOIL_TEXTURE_LABELS` | `{1: 'Clay', 2: 'Silty Clay', 3: 'Sandy Clay', 4: 'Clay Loam', 5: 'Silty Clay Loam', 6: 'Sandy Clay Loam', 7: 'Loam', 8: 'Silt Loam', 9: 'Sandy Loam', 10: 'Silt', 11: 'Loamy Sand', 12: 'Sand'}` | `criteria.py:119` |
| `SOIL_DEFAULT_SCORE` | `0.3` | `criteria.py:133` |
| `LULC_SCORES` | `{1: 0.3, 2: 0.3, 3: 0.3, 4: 0.3, 5: 0.35, 6: 0.55, 7: 0.7, 8: 0.6, 9: 0.7, 10: 0.85, 11: 0.2, 12: 1.0, 13: 0.1, 14: 0.9, 15: 0.0, 16: 0.65, 17: 0.0}` | `criteria.py:146` |
| `LULC_LABELS` | `{1: 'Evergreen Needleleaf Forest', 2: 'Evergreen Broadleaf Forest', 3: 'Deciduous Needleleaf Forest', 4: 'Deciduous Broadleaf Forest', 5: 'Mixed Forest', 6: 'Closed Shrubland', 7: 'Open Shrubland', 8: 'Woody Savanna', 9: 'Savanna', 10: 'Grassland', 11: 'Permanent Wetland', 12: 'Cropland', 13: 'Urban and Built-up', 14: 'Cropland / Natural Vegetation Mosaic', 15: 'Permanent Snow and Ice', 16: 'Barren', 17: 'Water Bodies'}` | `criteria.py:165` |
| `LULC_DEFAULT_SCORE` | `0.3` | `criteria.py:184` |
| `RAINFALL_FLOOR` | `0.2` | `criteria.py:217` |
| `RAINFALL_QUANTILE_CUTS` | `(20.0, 40.0, 60.0, 80.0)` | `criteria.py:219` |
| `RAINFALL_QUANTILE_SCORES` | `(0.2, 0.4, 0.6, 0.8, 1.0)` | `criteria.py:220` |
| `RAINFALL_SOURCE_NOTE` | `None` | `criteria.py:224` |
| `DRAINAGE_DENSITY_WINDOW_KM` | `2.5` | `criteria.py:242` |
| `DRAINAGE_DENSITY_RAMP` | `((0.0, 0.1), (0.1, 0.25), (0.2, 0.5), (0.3, 0.72), (0.4, 0.88), (0.9, 1.0))` | `criteria.py:254` |
| `SETTLEMENT_DENSITY_THRESHOLD` | `400.0` | `criteria.py:277` |
| `SETTLEMENT_PEAK_KM` | `(1.0, 5.0)` | `criteria.py:278` |
| `SETTLEMENT_FALLOFF_KM` | `10.0` | `criteria.py:279` |
| `SETTLEMENT_SCORE_AT_ZERO` | `0.05` | `criteria.py:280` |
| `SETTLEMENT_FLOOR` | `0.1` | `criteria.py:281` |
| `SATISFIED_THRESHOLD` | `0.66` | `criteria.py:285` |
| `MIN_WEIGHT_COVERAGE` | `0.8` | `criteria.py:295` |
| `SUITABILITY_THRESHOLDS` | `(0.65, 0.85)` | `criteria.py:313` |
| `CLASSIFICATION_MODE` | `'fixed'` | `criteria.py:316` |
| `CRITERION_METHOD` | `dict of six human-readable method strings shown in the app` | `criteria.py:471` |

Other design constants:

| Constant | Value | Location |
|---|---|---|
| `DEFAULT_MAX_GRID_SIZE` | 450 cells (longer side) | `gis_analysis.py:27` |
| `DEFAULT_TOP_N` | 25 sites | `gis_analysis.py:28` |
| `DEFAULT_MIN_SEPARATION_KM` | 5.0 km between sites | `gis_analysis.py:29` |
| `KM_PER_DEG_LAT`, `KM_PER_DEG_LON_EQUATOR` | 110.574, 111.320 | `gis_analysis.py:32-33` |
| Tile grid for stage-1 extraction | 5 × 5 | `score_stack` call, `gis_analysis.py:935` |
| Tie-break coefficient | 1e-3 × tie-break raster | `gis_analysis.py:544` |
| Baseline pairwise matrix (order slope, rainfall, drainage, soil, lulc, population) | rows `[1,1/3,3,2,4,5]`, `[3,1,5,3,6,7]`, `[1/3,1/5,1,1/2,2,3]`, `[1/2,1/3,2,1,3,4]`, `[1/4,1/6,1/2,1/3,1,2]`, `[1/5,1/7,1/3,1/4,1/2,1]` | `ahp.py:86-93` |
| Random index RI | n=6 → 1.24 (table for n = 1…10) | `ahp.py:68-71` |
| CR acceptance | < 0.10 | `ahp.py:119`; `utils/ui.py:138` |
| Default (baseline) weights | rainfall 0.4285, slope 0.2254, soil 0.1535, drainage 0.0932, lulc 0.0597, population 0.0397; CR 0.0235 (app shows 0.0236, see 09) | `ahp_engine.calculate_weights()` (run) |
| Scenarios | Baseline (rainfall-led), Maximise recharge, Community-focused, Low-earthwork siting, Fertile farmland | `ahp.SCENARIOS` |
| Fuzzy spread | ±1 Saaty step, clipped to [1, 9] | `algorithms.FUZZY_DELTA`, `SAATY_MIN/MAX` (`algorithms.py:128-129`) |
| Sensitivity | ±20% default (`DEFAULT_DELTA = 0.20`); UI offers 10/20/30; top 10 sites (`DEFAULT_TOP_N = 10`) matched within 2.0 km | `sensitivity.py:34-36`; `views/robustness.py:34` |
| Consensus | top 25 per variant, matched within 2.0 km | `consensus.py:30-31` |
| CHIRPS NoData cut-off | ≤ −100 → NoData | `build_rainfall.NODATA_CUTOFF` (`build_rainfall.py:46`) |
| SCS-CN | design storm 100 mm; default CN 70; default soil group C for unmapped codes; Ia = 0.2 S | `derived_maps.py:67-110` (`HSG_FROM_SOIL`, `DEFAULT_HSG`, `DEFAULT_CN`, `DEFAULT_STORM_MM`) |
| Validation | seed 42, 10,000 background cells, 2,000 bootstraps | `tools/validate_mgnrega.py:40-42` |
| Works–site overlap radius | 600 m (`OVERLAP_KM = 0.6`) | `utils/structures.py:33` |
| Farmland context radius | 1 km | `utils/structures.py:128` |

## Data structures

### Cached criteria stack (returned by `build_criteria_stack`, `gis_analysis.py:832-844`)

Measured on the current data:

| Key | Shape / type | dtype |
|---|---|---|
| `normalized_rasters` | dict of 6: slope, rainfall, soil, lulc, population, drainage | each (450, 422) float32, 0–1, NaN outside the district |
| `raw_rasters` | dict of 5: slope, rainfall, soil, lulc, population | each (450, 422) float64 |
| `settlement_distance_km` | (450, 422) | float32 |
| `drainage_density` | (450, 422) | float32, km/km² |
| `district_mask` | (450, 422) | bool, 123,555 True |
| `transform` | `affine.Affine` | |
| `shape` | tuple (450, 422) | |
| `boundary_gdf`, `rivers_gdf` | GeoDataFrame (1 polygon; 776 lines) | |
| `status`, `notes` | str, list of str | |

Total array memory is 13.9 MB. The cache is the module-level dict `_STACK_CACHE`, keyed
by `(abspath(data_dir), max_grid_size)` (`gis_analysis.py:656, 674`).

### Result dict (returned by `score_stack`)

- **Keys:** `status`, `weights`, `consistency_ratio`, `algorithm`, `criteria_used`,
  `criterion_method`, `suitability_raster` (450×422 float32), `suitability_transform`,
  `suitability_shape`, `classified_raster` (1 Low, 2 Medium, 3 High), `area_statistics`,
  `boundary_gdf`, `rivers_gdf`, `high_suitability_gdf`, `top_locations_gdf`, `notes`,
  `top_locations`, `top_locations_details`.
- **`area_statistics`:** `{total_km2, classes: {High, Medium, Low: {area_km2, percent,
  percent_exact, pixels}}}`.

### Site record (`top_locations_details[i]`)

| Field | Type |
|---|---|
| `rank` | int, 1–25, by score descending |
| `lon`, `lat` | float, EPSG:4326 |
| `suitability_score` | float, rounded to 3 dp |
| `criteria_scores` | dict of 6: drainage, lulc, population, rainfall, slope, soil, each 0–1 to 3 dp |
| `criteria_satisfied` | list of criteria scoring ≥ 0.66 (`SATISFIED_THRESHOLD`) |
| `raw_values` | dict: `slope_deg`, `soil_class`, `lulc_class`, `settlement_km`, `drainage_density` |

### Session-state keys (Streamlit)

Source: `docs/UI_INVENTORY.md`, "Session-state keys that must keep their meaning".

| Group | Keys |
|---|---|
| Results | `analysis_result`, `result_key`, `algo_sites`, `algo_sites_key`, `sensitivity`, `map_removal`, `single_param`, `consensus`, `algo_comparison` |
| Widgets | `scenario`, `algorithm`, `compare_site_a`, `compare_site_b`, `consensus_axis`, `sens_delta`, `sites_scenario`, `sites_method`, `matrix_editor_<scenario>` |
| Internal | `_active`, `_site_ctx`, `_matrix_applied`, `_map_cache`, `_map_focus`, `_pending_sidebar`, `_sites_combinations`, `_sensitivity_for`, `_consensus_for`, `_consensus_new`, `_comparison_for`, `_keep_<widget>` mirrors |

### Export schemas

Generated by calling the export functions on the baseline result.

**Sites CSV** (`exports.sites_csv`):
- **Provenance:** 5 comment lines starting with `#`.
- **Columns (22):** `rank, longitude, latitude, suitability_score, score_rainfall,
  contrib_rainfall, score_slope, contrib_slope, score_soil, contrib_soil, score_drainage,
  contrib_drainage, score_lulc, contrib_lulc, score_population, contrib_population,
  slope_deg, soil_class, lulc_class, drainage_density_km_per_km2,
  settlement_distance_km, criteria_satisfied`.
- **Rows:** 25.

**Sites GeoJSON** (`exports.sites_geojson`):
- **Top-level keys:** `type`, `name`, `crs`, `metadata`, `features`.
- **Features:** 25, each a Point.
- **Properties:** the same fields as the CSV, minus longitude and latitude (which are
  the geometry).

**Suitability GeoTIFF** (`exports.suitability_geotiff`):
- **Grid:** 422 × 450, float32, EPSG:4326, NoData −9999.
- **Tags:** `CLASSIFICATION`, `CONSISTENCY_RATIO`, `GENERATED_BY`, `GENERATED_ON`,
  `UNITS`, `WEIGHTS`, `AREA_OR_POINT`.
- **Classified variant:** `exports.classified_geotiff` gives 1/2/3 classes. It is written
  by `python exports.py` and not offered in the app.

**Map PNG** (`exports.map_png`): 1350 × 1350 RGBA at 150 dpi.

**Consensus CSV** (`consensus.consensus_csv`):
- **Columns:** `consensus_rank, longitude, latitude, variants_selecting, of_possible,
  unanimous, borda_score, best_score, mean_score, best_rank, mean_rank, selected_by,
  slope_deg, …` (raw values follow).
- **Rows:** 35 across algorithms, 61 across scenarios.

## UI design

**Screenshots:** 1440 × 900 viewport, full page, dark theme. Taken with Playwright and
Edge from a local run on 18 Nov 2026, after "Run Suitability Analysis" with the defaults.

| Page | Screenshot | Widgets and outputs |
|---|---|---|
| Sidebar (on every page) | in all shots | Page links (5); Run Suitability Analysis; Scenario select; rationale and priority table; Edit pairwise matrix (dialog: grid editor, CR preview, Apply, Cancel); Algorithm select; CR message; weights list; data-status line and link; About |
| Map | `screenshots/ui_map.png`, `screenshots/ui_map_popup.png` | 4 metrics; Folium map with layer box, legend and data-layer panel (all collapsible); site and readout popups; agreement caption and link; threshold note; marker note and "Clear marker" when a site is sent from Candidate sites |
| Candidate sites | `screenshots/ui_sites.png`, `screenshots/ui_sites_compare.png` | Scenario and method pickers; rationale, method note, weights with changes; 10 site cards (View on map, Details, photo links); Site A and Site B selects; score difference metric; A/B cards; criterion table; TOPSIS note; link to downloads |
| Robustness | `screenshots/ui_robustness.png`, `screenshots/ui_robustness_results.png` | Tabs: Sensitivity (slider, button, 3 metrics, 3 tables), Consensus (radio, button, metrics, table, agreement map, 2 downloads), Algorithm comparison (button, 2 tables); "Computed for" lines |
| Agreement with recorded works | `screenshots/ui_agreement.png` | Caveat info box; 3 metrics with captions; paper sentence (baseline only); link to the map |
| Method | `screenshots/ui_method.png`, `screenshots/ui_method_390px.png` (phone width) | 4 download buttons; AHP Weights expander; scoring expander; scenario and algorithm descriptions; data status (8 files); notes |

## Sequence: "Run Suitability Analysis" to the rendered map

Streamlit re-executes `app.py` from the top on every interaction. Here is the order of
calls on the click, with the stack not yet cached and the Map page open.

1. **Page set-up.** `st.set_page_config`; `st.navigation([...5 pages])`; CSS and header.
   Any `_pending_sidebar` values are applied (`app.py:282`).
2. **`st.button("Run Suitability Analysis")`** returns True (`app.py:287`).
3. **Scenario.** `st.selectbox("Scenario")`, then `ahp_engine.matrix_for_scenario(name)`
   and `ui.render_scenario_priorities`.
4. **Matrix.** `ui.matrix_table(...)`, then `ui.reciprocal_matrix(...)`. If one was
   applied, `_matrix_applied["matrix"]` is used instead.
5. **Algorithm and weights.** `st.selectbox("Algorithm")`, then
   `algorithms.weights_for_algorithm(name, matrix, criteria)`. This calls
   `ahp_engine.calculate_weights` or `algorithms.fuzzy_ahp_weights` and returns
   `(weights, aggregator, label)`.
6. **Consistency.** `ahp_engine.calculate_weights(matrix)` gives the CR, shown by
   `ui.cr_message`.
7. **Data status.** `ui.data_status()`.
8. **Active settings.** `st.session_state["_active"] = {...}`; then
   `weight_key = (algorithm, rounded weights)`.
9. **Build the stack:** `gis_analysis.build_criteria_stack(ui.DATA_DIR)`.
   1. `gpd.read_file` reads the boundary and rivers.
   2. `_make_common_grid(bounds, 450)` → `_pixel_size_km` → `_rasterize_boundary`.
   3. For each of 5 rasters: `_load_raster_to_grid` (rasterio `reproject`), then
      `_fill_nearest`.
   4. Scoring: `criteria.score_slope`, `score_percentile_benefit`, `score_categorical`
      (soil, lulc).
   5. Settlement mask (≥ 400/km²) → `_distance_km` → `criteria.score_settlement_distance`.
   6. `_river_length_grid` → `_drainage_density` → `criteria.score_drainage_density`.
   7. Mask to the district; store in `_STACK_CACHE`.
10. **Score:** `gis_analysis.score_stack(stack, weights, cr, aggregator=..., algorithm=...)`.
    1. Aggregate with the WLC or TOPSIS aggregator (coverage gate included).
    2. `_classify_suitability`, then `_area_statistics`.
    3. `_tiebreak_raster`, then `_extract_top_locations` (tiles, then global maxima,
       5 km separation, `_rank_by_score`).
    4. Per-site criterion scores and raw values.
    5. `rasterio.features.shapes` builds `high_suitability_gdf`, then
       `top_locations_gdf`.
11. **Store.** The result goes into `st.session_state["analysis_result"]` and
    `result_key`; then the provisional-data banner, if set.
12. **Run the page:** `pg.run()` executes `views/map.py`.
    1. `ui.require_result()`, `ui.active()`.
    2. `st.metric` × 4 from `area_statistics`.
    3. Map cache check on (result_key, matrix, scenario). On a miss, for each of the 4
       algorithms: `weights_for_algorithm` → `score_stack(..., extract_sites=False)`,
       giving the algorithm site overlays.
    4. `utils.map_renderer.render_map(result, stack, site_context=ui.site_contexts(result),
       algorithm_sites, water_works=structures.load_water_works(),
       confirmed_structures=structures.load_confirmed())`, which returns Folium HTML
       with `map_panels.js` and the data layers inlined.
    5. `st.components.v1.html(page_html, height=620)` renders the map in an iframe.
    6. `ui.works_enrichment(result)` → agreement caption; threshold note.
