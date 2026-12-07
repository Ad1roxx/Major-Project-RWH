"""
restore_grid_layers.py
──────────────────────
Emergency restore of the five input rasters that `.gitignore` keeps out of git
(data/rainfall.tif, slope.tif, soil_texture.tif, lulc.tif, population.tif).

Source: the analysis-grid copies that ARE tracked in git,
    outputs/figures/qgis/inputs/raw_<layer>.tif
(450 x 422 cells, EPSG:4326, float32; written by tools/prep_map_layers.py for the
QGIS figures). These are the pipeline's own reprojected, gap-filled raw values, so
feeding them back in reproduces the baseline result.

Checked on 2026-12-06 against the tracked paper numbers:
  * baseline AHP+WLC: High 6.44 % (735.0 km², 7,966 cells), Medium 52.48 %, Low 41.08 %,
    25 sites, rank 1 = 0.957 at 79.6825 E, 20.3645 N  -> identical
  * python algorithms.py: all four variants (High 6.44 / 5.65 / 6.04 / 4.92 %,
    top-10 overlap, Spearman, class agreement) -> identical
  * python tools/smoke_test.py -> all checks passed
  * tools/paper_figures.py vs paper_pack_v5/PAPER_NUMBERS.txt -> NOT byte-identical:
    about one cell in 123,555 lands on the other side of the 0.65 Medium/Low cut
    (Medium 5,988.8 vs 5,988.7 km²) and a few histogram bins differ by 1-2 cells.
    Treat restored layers as fit for the demo and for development, NOT as the
    source of record for paper numbers. Quote paper numbers from the tracked
    PAPER_NUMBERS.txt / VALIDATION_NUMBERS.txt until the native rasters are rebuilt.

What this does NOT restore: the native-resolution sources (CHIRPS annual
globals, HydroSHEDS DEM, SoilGrids, MODIS, WorldPop). Section 12 of
tools/paper_figures.py (CHIRPS per-year means) and build_rainfall.py need the
CHIRPS files and will still fail.

Usage (repo root, venv active):
    python -P tools/restore_grid_layers.py            # copy, refuse to overwrite
    python -P tools/restore_grid_layers.py --verify   # copy, then run the baseline and check it
    python -P tools/restore_grid_layers.py --force    # overwrite existing data/*.tif
"""

import argparse
import os
import shutil
import sys

# tools/inspect.py shadows the standard-library inspect module when a script in
# tools/ is run as `python tools/x.py` (the repo's other tools are run with
# `python -P`). Drop this folder from the import path so either way works.
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "outputs", "figures", "qgis", "inputs")
DATA = os.path.join(ROOT, "data")

LAYERS = {                       # tracked grid copy -> name the pipeline expects
    "raw_rainfall.tif":   "rainfall.tif",
    "raw_slope.tif":      "slope.tif",
    "raw_soil.tif":       "soil_texture.tif",
    "raw_lulc.tif":       "lulc.tif",
    "raw_population.tif": "population.tif",
}

EXPECTED = {                     # baseline AHP+WLC, from paper_pack_v5/PAPER_NUMBERS.txt
    "high_pct": 6.44,
    "high_km2": 735.0,
    "n_sites": 25,
    "top_score": 0.957,
    "top_lon": 79.6825,
    "top_lat": 20.3645,
}

NOTE = """# data/ restored from analysis-grid copies

The rasters in this folder named rainfall.tif, slope.tif, soil_texture.tif,
lulc.tif and population.tif were restored by tools/restore_grid_layers.py from
outputs/figures/qgis/inputs/raw_*.tif after the original native-resolution files
were lost (laptop SSD wiped, Dec 2026). They reproduce the baseline map exactly but
are not byte-identical to the originals for every downstream number. See the
docstring of tools/restore_grid_layers.py. Rebuild the native rasters from source
(docs/METHODOLOGY.md names each product) to retire this note.
"""


def restore(force: bool) -> int:
    os.makedirs(DATA, exist_ok=True)
    missing = [s for s in LAYERS if not os.path.exists(os.path.join(SRC, s))]
    if missing:
        print("ERROR: tracked grid copies missing:", ", ".join(missing))
        return 1
    clash = [d for d in LAYERS.values() if os.path.exists(os.path.join(DATA, d))]
    if clash and not force:
        print("Refusing to overwrite existing files:", ", ".join(clash))
        print("Re-run with --force if you really want to replace them.")
        return 1
    import rasterio
    for src, dst in LAYERS.items():
        s, d = os.path.join(SRC, src), os.path.join(DATA, dst)
        shutil.copyfile(s, d)
        with rasterio.open(d, "r+") as r:
            r.update_tags(restored_from=f"outputs/figures/qgis/inputs/{src}",
                          restored_by="tools/restore_grid_layers.py")
        print(f"  {src:20s} -> data/{dst}")
    with open(os.path.join(DATA, "RESTORED_FROM_GRID.md"), "w", encoding="utf-8") as f:
        f.write(NOTE)
    print("Wrote data/RESTORED_FROM_GRID.md")
    return 0


def verify() -> int:
    sys.path.insert(0, ROOT)
    from gis_analysis import run_ahp_analysis
    r = run_ahp_analysis(DATA)
    hi = r["area_statistics"]["classes"]["High"]
    top = r["top_locations"][0]
    got = {
        "high_pct": hi["percent"],
        "high_km2": hi["area_km2"],
        "n_sites": len(r["top_locations"]),
        "top_score": top["suitability_score"],
        "top_lon": round(top["lon"], 4),
        "top_lat": round(top["lat"], 4),
    }
    ok = True
    for k, v in EXPECTED.items():
        same = abs(got[k] - v) < 1e-9 if isinstance(v, float) else got[k] == v
        print(f"  {k:10s} expected {v!s:>9}  got {got[k]!s:>9}  {'ok' if same else 'MISMATCH'}")
        ok &= same
    print("VERIFY PASSED" if ok else "VERIFY FAILED")
    return 0 if ok else 2


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--force", action="store_true", help="overwrite existing data/*.tif")
    ap.add_argument("--verify", action="store_true", help="run the baseline afterwards and compare")
    a = ap.parse_args()
    rc = restore(a.force)
    if rc == 0 and a.verify:
        rc = verify()
    sys.exit(rc)
