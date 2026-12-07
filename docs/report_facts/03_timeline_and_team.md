# 03: Timeline and team (for the SPMP)

## What git can and can't tell us

- **Commits:** 11, all from one author account, `Ad1roxx`.
  - Command: `git shortlog -sn HEAD` → `11 Ad1roxx`.
- **Dates:** 3 Oct 2026 to 2 Nov 2026.
  - Command: `git log --date=short --pretty="%ad %an %s"`.
- **Earlier work isn't in git.** It is recorded in `CHANGELOG.md`, which says it "stands
  in for git history until the repository is initialised". It has dated entries from
  29 Jul 2026, and `docs/archive/CHANGES_SINCE_INITIAL_ZIP.md` reconstructs the history
  before that, without dates.
- **No per-person record exists.** Git can't say what each of the four team members did:
  every commit is under one account, and `CHANGELOG.md` names no authors. Team roles
  must come from the team, not from this repository.

### Commits per month (`git log --date=format:%Y-%m --pretty=%ad | sort | uniq -c`)

| Month | Commits | Messages |
|---|---|---|
| 2026-10 | 7 | Initial commit (3 Oct); PNG-only figures, rescope method claims (3 Oct); soil legend correction, figure review, v4 paper pack (26 Oct); web map data layers and overlays (26 Oct); validation against MGNREGA works and CGWB (26 Oct); QGIS figures and paper_pack_v5 (26 Oct); changelog, runbook, presentation materials (26 Oct) |
| 2026-11 | 4 | UI phases 1, 2, extras and 3 (all 2 Nov), merged into `main` by fast-forward |

The 26 Oct commits bundle work dated 2–20 Oct in `CHANGELOG.md`.

### Files touched, single author (`git log --author=Ad1roxx --name-only`, grouped by top folder)

| Folder or file | File-changes |
|---|---|
| `outputs/` | 155 |
| `docs/` | 111 |
| `paper_pack_v5/` | 50 |
| `review_pack/` | 23 |
| `tools/` | 22 |
| `paper_pack/` | 22 |
| `data/` | 21 |
| `utils/` | 16 |
| `views/` | 10 |
| `app.py` | 6 |
| `CHANGELOG.md` | 6 |
| `RUNBOOK.md` | 4 |

## Work by month (from `CHANGELOG.md` entry headings, plus git)

| Month | Main work | Source |
|---|---|---|
| Before Jul 2026 (undated) | First end-to-end AHP/MCDA pipeline and the single-page Streamlit app: slope and soil layers added, faster common-grid processing, best-per-tile site extraction, map with criteria breakdown, site comparison | `docs/archive/CHANGES_SINCE_INITIAL_ZIP.md` §§1–6 |
| Jul 2026 | **Sprint 1 (29 Jul):** min–max normalisation replaced by documented reclassification (`criteria.py`); explicit class lookups for soil and land cover; true district mask (area 11,412 km², 99.7%); fixed class thresholds replace terciles; gap fill; per-pixel renormalisation and 80% coverage gate; tie-break; natural-language layer removed from scope | `CHANGELOG.md` 2026-07-29 |
| Aug 2026 | **4 Aug:** 11-year CHIRPS v3.0 rainfall built in code (undeclared −9999 guard); drainage density replaces distance-to-river; SCS-CN runoff maps. **8 Aug:** flat step classes replaced by interpolated ramps (973 tied cells fixed); **Sprint 2**: exports, editable matrix, scenarios, cached two-stage pipeline (re-score 0.15 s), sensitivity. **12 Aug:** **Sprint 3**: pluggable MCDA engines (WLC, TOPSIS, Fuzzy-AHP) and the validation harness; Fuzzy-AHP spread corrected; `tools/inspect.py`; read-only matrix bug fixed and smoke test added; ranks-follow-score bug fixed; runbook. **23 Aug:** guide feedback: fertile-farmland scenario, consensus view, Spearman ρ. **25 Aug:** deck review; OSM structure diagnostic | `CHANGELOG.md` 2026-08-04 to 2026-08-25 |
| Sep 2026 | No dated `CHANGELOG.md` entries. `docs/PAPER_DATA_HANDOFF.md` records benchmarks measured on 27 Aug and `tools/paper_figures.py` committed on 25 Sep | `docs/PAPER_DATA_HANDOFF.md` §15 and "Reproduction" |
| Oct 2026 | **2 Oct:** soil legend corrected and every result re-run. **3–4 Oct:** git initialised; figure review rounds 3–14; area-weighted class shares; rounding bug removed; paper draft v3 audited; Loam robustness check. **4 Oct:** MGNREGA geotags pulled (82,289 records); blinded photo-labelling set. **7 Oct:** data layers on the browser map. **18 Oct:** photo audit results; MGNREGA works on the map. **20 Oct:** QGIS figures; MGNREGA validation run (AUC 0.661); CGWB comparison; paper_pack_v5 | `CHANGELOG.md` 2026-10-02 to 2026-10-20; git |
| Nov 2026 | **2 Nov:** UI overhaul in 3 phases on branch `ui-overhaul` (five pages, matrix dialog, collapsible map panels, site picker by combination, view on map, robustness labels, narrow-screen layout), merged to `main` | `CHANGELOG.md` 2026-11-02; git `1eb23f1`…`b7e8afe` |

## Milestones

| Milestone | Date | Evidence |
|---|---|---|
| First end-to-end pipeline run | before 29 Jul 2026, exact date not recorded | `docs/archive/CHANGES_SINCE_INITIAL_ZIP.md` §3 "AHP/MCDA pipeline integrated end-to-end" |
| Switch from min–max to reclassification | 29 Jul 2026 | `CHANGELOG.md` "Sprint 1: methodological correctness" |
| Real rainfall (CHIRPS v3.0, 2014–2024) | 4 Aug 2026 | `CHANGELOG.md` 2026-08-04 (a) |
| Interpolated ramps (tied sites fixed) | 8 Aug 2026 | `CHANGELOG.md` 2026-08-08 (a) |
| Two-stage cached pipeline, scenarios, sensitivity, exports | 8 Aug 2026 | `CHANGELOG.md` 2026-08-08 (b) |
| Four algorithm variants (2 × 2) | 12 Aug 2026 | `CHANGELOG.md` 2026-08-12 (b) "Sprint 3: pluggable MCDA engines" |
| Smoke test introduced | 12 Aug 2026 | `CHANGELOG.md` 2026-08-12 (d) |
| Fifth scenario (fertile farmland), consensus, Spearman | 23 Aug 2026 | `CHANGELOG.md` 2026-08-23 |
| Soil-legend fix | 2 Oct 2026 | `CHANGELOG.md` 2026-10-02; `docs/SOIL_LEGEND_CORRECTION.md` |
| Git repository created | 3 Oct 2026 | commit `6a0305b` |
| MGNREGA data pulled | 4 Oct 2026 | `CHANGELOG.md` 2026-10-04 (seventh entry) |
| Photo audit results | 18 Oct 2026 | `CHANGELOG.md` 2026-10-18 |
| Agreement test (validation run) and CGWB comparison | 20 Oct 2026 | `CHANGELOG.md` 2026-10-20 (later, evening) |
| Paper figures: generated set complete | 4 Oct 2026 | `CHANGELOG.md` 2026-10-04 (third entry) "the generated set is done" |
| Paper figures: QGIS map set | 20 Oct 2026 onwards | `CHANGELOG.md` 2026-10-20; commit `9c747a0` |
| UI overhaul merged | 2 Nov 2026 | commits `1eb23f1`, `075776c`, `026829f`, `b7e8afe` |

## Planning documents in the repo

**`TODO.md`** (backlog), headings:
- A. Before the report / final submission
  - A0. Paper — parked until validation is done
  - A1. Buffered re-export of rivers and population — *deferred 2026-08-04*
  - A1b. Digitise known RWH structures — *the highest-leverage task* · **CURRENT FOCUS**
  - A2. ~~Verify the soil class coding~~ — resolved 2026-10-02
  - A3. Review assumptions with the project guide
  - A4. Presentation slides still out of date
- B. Sprint 2 — decision-support features ✅ **DONE 2026-08-08**
- C. Sprint 3 — validation and contribution
- C2. Sprint 4 — Multiple suitability algorithms, including a learned model (S4.1–S4.7:
  label dataset, feature matrix, models, validation, comparison against AHP, pluggable
  scoring engines, automated report generation)
- C3. Data-quality upgrades — finer input layers (C3.1–C3.7)
- D. Optional / if asked
- D4. Land value / acquisition data — to make a real cost scenario possible (D4.1–D4.4)
- D5. Outstanding code-side work (no new data needed)
- E. Housekeeping

**`docs/UI_OVERHAUL_PLAN.md`:** Hard rules · Phase 1: quick wins, single page · Phase 2:
five pages with shared state · Phase 3: polish · Reporting.

**`docs/VALIDATION_PROTOCOL.md`:**
1. What the harness already does
2. The only blocker: 150–300 verified structure locations
3. Five ways to invalidate your own validation
4. Running it
5. Interpreting the result
6. Validation that needs no structure inventory
7. Code that would need adding
8. Realistic assessment

**`docs/PHOTO_LABELLING_PROTOCOL.md`:**
1. Labels
2. Edge cases
3. What counts as a positive
4. Inclusion rule for a category segment
5. Agreement and resolution
6. Sign-off
7. Deviations

**`docs/FIGURE_REVIEW_PROTOCOL.md`:**
- 0. The thirty-second version
- 1. Automated checks
- 2. Settled decisions
- 3. Recurring defect taxonomy
- 4. Current status
- 4b. Review status after round 10
- 5. Traps in this codebase
- 6. Working agreements
- 7. Where the numbers live

There is no issue tracker: the repo has no `.github/` folder, and no issues are referenced.

## Risks that actually occurred

| Type | What happened | Effect / response | Source |
|---|---|---|---|
| Data error | Soil raster lost its legend in a desktop re-export; 3 of 4 classes misnamed | High share moved −12.07 pp when fixed; every result re-run | `docs/SOIL_LEGEND_CORRECTION.md`; paper §3.5 |
| Data error | CHIRPS files store −9999 without declaring it as NoData | Unguarded mean −6,947 mm vs 889.6 mm; guard at ≤ −100 added | `CHANGELOG.md:2245`; `build_rainfall.py:46` |
| Data error | `data/dem.tif` is 100% NoData | Unused; slope taken from the QGIS-derived `slope.tif` | internal notes |
| Data gap | No verified RWH structure inventory exists | AUC harness reports `missing_data`; MGNREGA works used instead, with a photo audit | `TODO.md` A1b; `docs/VALIDATION_PROTOCOL.md` §2 |
| Data quality | MGNREGA categories are mostly not harvesting structures (17–50% in the photo audit) | Agreement reported as a lower bound | paper §5.10 |
| Tool problem | rasterio 1.5.0 installed without compiled extensions on Windows (`ModuleNotFoundError: rasterio._base`) | Pinned `<1.5.0` | `requirements.txt` version note; `CHANGELOG.md:2447` |
| Tool problem | `st.data_editor` returns a read-only buffer, which crashed the app on load | Copy with `np.array(..., copy=True)`; smoke test added | `CHANGELOG.md` 2026-08-12 (d) |
| Tool problem | `streamlit run` doesn't execute the script until a browser connects, so "server starts" hid bugs | `AppTest`-based smoke test | `CHANGELOG.md` 2026-08-12 (d) |
| Tool problem | `tools/inspect.py` shadowed numpy's `inspect` import | Script strips its own folder from `sys.path` | `CHANGELOG.md:2242` |
| Tool problem | Folium `FastMarkerCluster` ignores `show=False` | Wrapped in a `FeatureGroup` | `CHANGELOG.md:95` |
| Tool problem | `st.components.v1.html` deprecated upstream | Streamlit pinned `<1.62` | `requirements.txt`; `CHANGELOG.md` 2026-11-02 phase 2 |
| Method error | First Fuzzy-AHP used a multiplicative spread that cancels, reproducing crisp weights | Additive spread | `CHANGELOG.md:2152`; `algorithms.py` `_to_tfn` docstring |
| Method error | Differences of rounded class shares quantised effects to 0.01 pp | One share function; smoke-test guard | `CHANGELOG.md` 2026-10-03 (third and fourth entries) |
| Method error | A netted decomposition reported 77%; a partition gives 50.3% | Replaced; smoke test checks the partition | `CHANGELOG.md` 2026-10-03 (seventh entry) |
| Measurement error | A "0.90 s" stack-build time didn't match the code (0.23 s compute, 2.71 s cold) | Corrected wording | `docs/PAPER_DATA_HANDOFF.md:661` |
| Scope change | Natural-language query layer removed | Out of scope from 29 Jul | `CHANGELOG.md` 2026-07-29 ("natural-language layer was removed from the project scope") |
| Scope change | Groundwater-depletion framing dropped after reading CGWB and GSDA assessments (all blocks Safe) | Project framed as surface runoff capture | paper §1.1; `CHANGELOG.md` 2026-10-20 (evening) |
| Scope change | ML model (Sprint 4) and ReportLab report not started | Future work | `TODO.md` C2 |
