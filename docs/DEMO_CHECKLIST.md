# Demo checklist

Rainwater-harvesting site suitability for Chandrapur district. One page for the presenter.

## 1. Before the demo

Repo root, PowerShell:

```
venv\Scripts\Activate.ps1
python -P tools/restore_grid_layers.py     # only if data\*.tif are missing (fresh clone); add --verify, expect VERIFY PASSED
python -P tools/smoke_test.py              # optional pre-flight; must end "all checks passed" (many harmless Streamlit deprecation warnings)
python exports.py                          # writes the fallback PNG, sites CSV/GeoJSON and GeoTIFFs (git-ignored, so run it on this machine)
streamlit run app.py                       # open http://localhost:8501
```

Sidebar: choose Scenario (Baseline (rainfall-led) is the default story) and Algorithm (AHP + WLC), then click **Run Suitability Analysis**. Until you do, every page shows a "Run the analysis" empty state. Afterwards the sidebar shows "Consistency Ratio 0.0236 - acceptable".

## 2. The five pages, in order (Baseline + AHP + WLC)

1. **Map** - District analysed 11,412 km2; High 6.4% (735 km2), Medium 52.5% (5,988 km2), Low 41.1% (4,689 km2). Say: 11.0% of existing MGNREGA water works lie in High zones (1.71x the area share); these are category codes, not verified structures.
2. **Candidate sites** - 25 ranked sites, score 0.957 (rank 1, 79.6825 E, 20.3645 N) down to 0.854 (rank 25). Click "View on map" to jump to a site; use the two-site comparison ("Score difference (Site A - Site B)").
3. **Robustness** - tabs Sensitivity ("Run sensitivity"), Consensus ("Compute consensus"), Algorithm comparison ("Compare all algorithms"). High % by algorithm: AHP+WLC 6.44, AHP+TOPSIS 5.65, Fuzzy-AHP+WLC 6.04, Fuzzy-AHP+TOPSIS 4.92.
4. **Agreement with recorded works** - Works in High zones 11.0%; District in High zones 6.44%; High-zone ratio 1.71x. Computed on all 8,243 MGNREGA water works (WC/WH) in the scored area. The paper's 1.93x uses 3,119 works thinned to one per neighbourhood. The works are category codes, not verified structures (photo audit: about 17-50% show a harvesting structure).
5. **Method** - method description and the four export (download) buttons.

## 3. Headline numbers (paper_pack_v5/PAPER_NUMBERS.txt, outputs/validation/VALIDATION_NUMBERS.txt)

- High suitability 6.44 %, 735.0 km2.
- 25 sites, scores 0.957 to 0.854.
- ROC AUC 0.661 [0.650, 0.672]. Present it as a lower bound on agreement, not as accuracy: most recorded works are not harvesting structures, which dilutes the AUC toward 0.5.
- Consistency ratio: the paper reports 0.0235; the app shows 0.0236. This is deliberate: the app builds the scoring matrix from the editable table rounded to 3 decimals (CHANGELOG.md, 2 Nov 2026 entries).

## 4. Known gaps - do not promise

- The map has no photo-confirmed structures overlay. Its files were in the git-ignored `reports/photo_audit/` and were lost with the disk; they cannot be regenerated.
- Say "category codes, not verified structures" whenever MGNREGA points come up.

## 5. If the app fails

Show `outputs/rwh_suitability_map.png` (made by `python exports.py`), then the paper figures in `outputs/figures/` (fig01 to fig22 and fig_val_*). Do not assign a topic to a specific figure unless you have checked it.
