# 07: Testing (for the STD)

## Test suite

- **No unit-test framework.** There is no pytest, no `tests/` folder and no CI. The smoke test docstring says "the project has no test framework,
  and this deliberately does not add one".
- **One test file:** `tools/smoke_test.py` (507 lines). It drives the real app through
  Streamlit's `AppTest` harness, so it is an end-to-end and integration test, plus
  regression checks.
- **Run:** `python tools/smoke_test.py`. It exits 0 if every check passes and 1 otherwise.

### Result of a run on 18 Nov 2026 (commit `b7e8afe`)

The run took 40 s with exit code 0. Its output:

```
Streamlit app smoke test
  ok    script loads
  ok    empty state: views/map.py
  ok    empty state: views/sites.py
  ok    empty state: views/robustness.py
  ok    empty state: views/agreement.py
  ok    empty state: views/method.py
  ok    run analysis (High 6.4%)
  ok    matrix dialog opens
  ok    applied matrix re-scores (High 6.2%)
  ok    scenario -> Maximise recharge (High 2.5%)
  ok    algorithm -> AHP + TOPSIS (High 0.4%)
  ok    algorithm -> Fuzzy-AHP + WLC
  ok    back to baseline (High 6.4%)
  ok    rank ordering (1..25, scores descending)
  ok    page renders: views/map.py
  ok    page renders: views/sites.py
  ok    page renders: views/robustness.py
  ok    page renders: views/agreement.py
  ok    page renders: views/method.py
  ok    export buttons (4)
  ok    Run sensitivity
  ok    Compute consensus
  ok    Compare all algorithms
  ok    robustness results and widgets survive changing page
  ok    site choice survives changing page
  ok    TOPSIS note and paper sentence follow the view
  ok    site picker matches the sidebar for all combinations
  ok    view on map
  ok    map follows the site's combination
  ok    marker cleared
  ok    site page re-scores after a scenario change
  ok    and back
  ok    class-transition decomposition partitions cells
  ok    no derived effect comes from a rounded share
  ok    class shares agree across every reporting path

all checks passed
```

Summary: **35 checks, 35 passed, 0 failed.**

- The "High 0.4%" line is printed while the scenario is still "Maximise recharge" (TOPSIS
  under that scenario), not the baseline.

### What each check does (functions in `tools/smoke_test.py`)

| Check | What it verifies | Kind |
|---|---|---|
| `main()` → `check(at, step)` (line 35) | No exception and no error element after each step | End-to-end |
| Empty state ×5 | Before a run, every page shows the "Run the analysis" message, not a blank page | End-to-end |
| Run / scenario / algorithm / back to baseline | Clicking Run gives a result, and switching re-scores (High share printed) | End-to-end |
| Matrix dialog and applied matrix | Dialog opens; an applied matrix changes the result; removing it restores the baseline | Integration |
| Rank ordering | Ranks 1–25 run in descending score order | Regression (12 Aug rank bug) |
| Page renders ×5; export buttons (4) | Each page renders with a result; 4 downloads present on Method | End-to-end |
| Run sensitivity / Compute consensus / Compare all algorithms | Each optional analysis runs without error | End-to-end |
| State survives changing page | Robustness results, slider and radio values, and the Site B choice kept after navigating away | Regression (UI state) |
| `check_notes_follow_view` (line 247) | TOPSIS note only under TOPSIS; the paper's 1.93× sentence only on baseline AHP + WLC; caveat box wording | Content |
| `check_site_combinations` (line 274) | For all 20 scenario × method combinations, the site picker's first site equals the sidebar's | Integration |
| View on map, follows combination, marker cleared | "View on map" reaches the Map page, the sidebar moves to the site's combination, "Clear marker" works | End-to-end |
| Site page re-scores after a scenario change, and back | Candidate sites page follows sidebar changes | End-to-end |
| `check_transition_partition` (line 428) | A class-transition decomposition partitions cells rather than netting totals | Regression (the 77% → 50.3% error) |
| `check_no_rounded_inputs` (line 365) | Static scan: no module subtracts a rounded `["percent"]` share; derived effects aren't all multiples of 0.01 pp | Regression (rounding bug) |
| `check_class_shares` (line 309) | Every path reporting a class share agrees with `class_share_pct` | Consistency |

## Coverage

- **Tool:** `coverage` 7.17.3, installed into a scratch folder, not the project venv.
- **Command:** `coverage run --source=. --omit="venv/*,tools/make_figures.py,tools/qgis_figures.py" tools/smoke_test.py`,
  then `coverage report`.
- **Not pytest-cov:** there are no pytest tests, so this measures the smoke test's
  coverage.

| Module | Statements | Missed | Coverage |
|---|---|---|---|
| ahp.py | 46 | 4 | 91% |
| algorithms.py | 132 | 14 | 89% |
| app.py | 67 | 5 | 93% |
| build_rainfall.py | 126 | 126 | 0% |
| consensus.py | 179 | 61 | 66% |
| criteria.py | 91 | 22 | 76% |
| derived_maps.py | 112 | 68 | 39% |
| exports.py | 123 | 30 | 76% |
| gis_analysis.py | 527 | 98 | 81% |
| sensitivity.py | 151 | 48 | 68% |
| setup_data.py | 59 | 59 | 0% |
| tools/smoke_test.py | 320 | 50 | 84% |
| utils/data_layers.py | 248 | 5 | 98% |
| utils/labels.py | 3 | 0 | 100% |
| utils/map_renderer.py | 307 | 27 | 91% |
| utils/structures.py | 142 | 6 | 96% |
| utils/ui.py | 180 | 14 | 92% |
| validation.py | 186 | 186 | 0% |
| views/agreement.py | 34 | 0 | 100% |
| views/map.py | 67 | 3 | 96% |
| views/method.py | 61 | 2 | 97% |
| views/robustness.py | 123 | 2 | 98% |
| views/sites.py | 171 | 10 | 94% |
| **Total** | **3455** | **840** | **76%** |

Not in the table:
- **Not imported by the app:** `tools/paper_figures.py`, `tools/validate_mgnrega.py`,
  `tools/ahp_audit.py`, `tools/inspect*.py`, `tools/pull_mgnrega.py`,
  `tools/prep_map_layers.py`, `tools/build_*.py`. The smoke test doesn't exercise them, so
  coverage can't see them.
- **Excluded on purpose:** `tools/make_figures.py`, and `tools/qgis_figures.py`, which
  needs QGIS.

## Checks built into the pipeline and tools

| Check | What it does | Location |
|---|---|---|
| AHP consistency ratio | CR < 0.10 test; the sidebar, dialog and Method page show "acceptable" or "inconsistent" | `ahp.AHPEngine.is_consistent` (`ahp.py:119-122`); `utils/ui.cr_message` (`utils/ui.py:137-142`); `views/method.py:61` |
| AHP matrix audit | 30 one-step perturbations (worst CR 0.0336); 4,000 random matrices, 1,013 accepted, all weights within the 40th–63rd percentiles | `tools/ahp_audit.py` (`CR_THRESHOLD = 0.10`, line 59); paper §4.2.1; `docs/AHP_MATRIX_AUDIT.md` |
| Area reconciliation | Computed district area 11,412.5 km² vs official 11,443 km² = 99.7% | `tools/paper_figures.py:601` ("3 internal cross-checks (area 99.7%, river length 0.08%, rainfall +/-20%)"); paper §3.2 |
| Binned river length | Binned channel length matches input geometry to 0.08% (2,765.6 vs 2,767.7 km) | `tools/paper_figures.py:601`; paper §3.4 |
| Rainfall plausibility | District mean compared with the long-term normal (±20%) | `tools/paper_figures.py:601`; paper §3.3 |
| CHIRPS NoData guard | Values ≤ −100 treated as missing | `build_rainfall.py:46, 91` |
| Undeclared-NoData detector | Profiler warns when values look like an undeclared −9999 fill | `tools/inspect.py`; `CHANGELOG.md:2245` |
| Coverage gate | A cell is scored only if ≥ 80% of the weight has data | `gis_analysis.py:365`; `algorithms.py:58, 98` |
| Negative control | Shuffled baseline must give AUC within 0.03 of 0.5, or the script stops (result 0.496) | `tools/validate_mgnrega.py:542-551` |
| Expected MGNREGA blocks | Exactly the 15 expected block codes | `tools/pull_mgnrega.py:63-64` (assert) |
| Site contribution sum | Rank 1's contributions must sum to its score | `tools/prep_map_layers.py:202` |
| Figure guards | Assertions on figure colours, bin edges, furniture placement and the fig22 vote count | `tools/make_figures.py:919, 948, 958, 1005, 3674` |
| QGIS export guards | Font present, layers load, labels placed, export succeeded | `tools/qgis_figures.py:67, 111, 121, 162, 360, 931` |
| Input validation | Errors for a bad consensus axis or mismatched quantile tables | `consensus.py:246`; `criteria.py:368` |

## Manual test cases (run 18 Nov 2026)

**How they were run:**
- **Browser:** local server, `streamlit run app.py` on port 8599, from commit `b7e8afe`.
  Each case was scripted in Playwright with Microsoft Edge (headless), clicking the real
  UI.
- **TC02:** run through Streamlit `AppTest`, because the matrix editor's grid is drawn on
  a canvas that the browser script can't type into.
- **Results:** all cases passed, and the browser logged 0 page errors.

| ID | Feature | Steps | Expected result | Actual result | Pass/Fail |
|---|---|---|---|---|---|
| TC01 | Run with default weights | Open the app; click "Run Suitability Analysis" | Baseline zones, CR acceptable, map drawn | High 6.4%, Medium 52.5%, Low 41.1%; sidebar "Consistency Ratio 0.0236 — acceptable"; map drawn | Pass |
| TC02 | Inconsistent matrix | Open "Edit pairwise matrix"; apply a matrix with Slope vs Rainfall = 9 | Red warning that the CR exceeds 0.10 | Before: "Consistency Ratio 0.0236 — acceptable". After: "Consistency Ratio 0.1614 — inconsistent, revise the judgements" (red `status-missing` style). No error. The analysis still re-scores with that matrix (CR 0.1614 stored): the warning doesn't block the run | Pass |
| TC03 | Switch scenario | Sidebar Scenario → "Maximise recharge" | Map rebuilt, High changes | High 2.5%; map rebuilt | Pass |
| TC04 | Switch algorithm | Sidebar Algorithm → "AHP + TOPSIS" | Heading and statistics change | Heading "Suitability Map · AHP + TOPSIS · Baseline (rainfall-led)"; High 5.7% | Pass |
| TC05 | Site A vs Site B | Candidate sites → Site B = rank 3 | Score difference and criterion table | Score difference +0.026; table shows 12 criterion percentages (6 per site) | Pass |
| TC06 | Exports download and open | Method → click Sites (CSV), Sites (GeoJSON), Suitability (GeoTIFF), Map (PNG); open each file | 4 valid files | `rwh_sites.csv` (25 rows, 22 columns after 5 comment lines); `rwh_sites.geojson` (25 Point features); `rwh_suitability.tif` (422 × 450, EPSG:4326, float32); `rwh_suitability_map.png` (1350 × 1350) | Pass |
| TC07 | Map layers toggle | Toggle each overlay on, off and back; select each basemap; choose a data layer | Each overlay changes the map; basemaps selectable; data layer draws | All 11 overlays changed the map's layer set and restored it; 2 basemaps selectable; data-layer dropdown has 13 options ("Rainfall (2014–2024 mean)" drawn) | Pass |
| TC08 | Popups | Open the rank-1 site popup; click the map | Site popup and click readout | Site popup "Rank #1 Suitability: 0.957 Coords: 79.68248, 20.36448 Satisfied: Rainfall (97.1%), Slope …"; readout "20.3314°N, 79.6656°E Suitability score 0.876 · High, Rainfall 1,662 mm/yr score 0.97 …" | Pass |
| TC09 | Sensitivity, consensus, algorithm comparison | Robustness → run each tab; download consensus CSV and agreement PNG | Tables appear with "Computed for"; downloads valid | Sensitivity 3 tables, Consensus 1 table, Algorithm comparison 2 tables, each with "Computed for"; `consensus_algorithms.csv` (35 rows) and `agreement_algorithms.png` (1350 × 1350) | Pass |
| TC10 | Navigation keeps state | After TC05 and TC09, go to Method, then back to Robustness and Candidate sites | Results and choices kept | 6 robustness tables still shown; Site B still "Rank #3 · 0.931 …" | Pass |
| TC11 | Narrow screens | Load at 900 × 700 and 390 × 800; run; visit all 5 pages | No horizontal overflow; map panels start collapsed | 900 px: 3 panels collapsed, max overflow 0 px. 390 px: 3 panels collapsed, max overflow 0 px | Pass |
| TC00 | Browser errors | Whole browser session | No JavaScript page errors | 0 page errors | Pass |

Related screenshots in `screenshots/`:
- `ui_map_popup.png` (TC08);
- `ui_sites_compare.png` (TC05);
- `ui_robustness_results.png` (TC09);
- `ui_method_390px.png` (TC11).

Earlier, similar browser checks in `CHANGELOG.md` 2026-11-02 report 53 of 53 passing
during the UI overhaul.

## Validation-script outputs (`tools/validate_mgnrega.py`)

| File | Content | Size | In git |
|---|---|---|---|
| `outputs/validation/VALIDATION_NUMBERS.txt` | Every reported number, with provenance (120 lines) | 9 KB | yes |
| `outputs/validation/validation_summary.json` | Machine-readable summary (249 lines) | 6 KB | yes |
| `outputs/validation/filter_ledger.csv` | Filter steps from 82,289 records to 3,119 presences (9 rows) | 1 KB | yes |
| `outputs/validation/asset_types_kept.txt` | Category decisions (26 lines) | 1 KB | yes |
| `outputs/validation/presences_final.gpkg` | The 3,119 presence points | 504 KB | yes |
| `outputs/validation/validation_points.csv` | Per-point scores for all surfaces (262,380 rows) | 23.8 MB | no, git-ignored |
| `outputs/validation/validation_criteria.csv` | Per-point criterion values (13,119 rows) | 1.3 MB | no, git-ignored |
| `outputs/figures/fig_val_roc.png`, `fig_val_scores.png`, `fig_val_gain.png` | ROC curves, score distributions, gain chart | — | yes |

**Also present but not run:** `validation.py`, the ROC-AUC harness for a verified
structure layer. It reports `missing_data`, because `data/rwh_structures.geojson` does not
exist, and it shows 0% coverage above.
