"""
tools/prep_inputs.py
--------------------
Rebuild the district-extent input rasters in data/ from the original source
products, instead of the low-resolution analysis-grid copies.

Layers written (all clipped to data/boundary.geojson, all-touched, with a
one-cell buffer so edge cells keep data):

  rainfall.tif      CHIRPS v3.0 annual files copied into data/, then
                    build_rainfall.py (mean of annual totals, EPSG:4326)
  slope.tif         HydroSHEDS 3" conditioned DEM -> EPSG:32644 (bilinear)
                    -> slope in degrees, Horn's method, z-factor 1
  soil_texture.tif  SoilGrids250m TEXMHT_M_sl1 -> EPSG:32644, nearest
  population.tif    WorldPop India 2020 density -> EPSG:32644, bilinear
  lulc.tif          only with --lulc: MODIS land cover, EPSG:4326, nearest

Only the district window is read from each source; the DEM zip is read in place
through GDAL's /vsizip/ and is never extracted. Nothing outside data/ is written.
The current data/*.tif files are copied to --backup-dir before the first rebuild.

Slope: GDAL's slope algorithm is implemented here in numpy (Horn 3x3 kernel with
separate x and y cell sizes, as gdaldem slope does). It is computed on the
reprojected DEM before masking, so cells at the district edge have neighbours.

Result (checked 7 Dec 2026 against paper_pack_v5/PAPER_NUMBERS.txt)
  rainfall   reproduces the paper exactly (district mean 1,492.9 mm; baseline
             High 6.44 %, same rank-1 site) and restores the CHIRPS per-year
             section of tools/paper_figures.py. USE THIS.
  slope, soil_texture, population   do NOT reproduce the paper: swapped in one
             at a time they move the baseline High share to 6.55 %, 6.45 % and
             6.22 % (the original clip and resampling settings were not
             recorded). Keep the restored grid copies for these layers; the
             rebuild is kept here only as a documented recipe.
  lulc       (--lulc with the MCD12Q1.061 LC_Type1 2024 AppEEARS GeoTIFF) is
             close but not exact: High 735.1 km2 instead of 735.0, and
             tools/paper_figures.py differs from the paper in 88 lines instead
             of 35. Keep the grid copy.

Usage (from the repo root)
    python -P tools/prep_inputs.py --only rainfall      # the recommended use
    python -P tools/prep_inputs.py --lulc path/to/MCD12Q1_LC_Type1.tif
    python -P tools/prep_inputs.py                      # all layers (see Result)
"""

from __future__ import annotations

import argparse
import math
import os
import shutil
import sys

import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject, transform_bounds
from rasterio.windows import Window, from_bounds

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

UTM = CRS.from_epsg(32644)
WGS = CRS.from_epsg(4326)

SRC = os.path.join(os.path.expanduser("~"), "Documents", "rwh-project", "rwh-sources")
DEFAULT_DEM = "/vsizip/" + os.path.join(SRC, "hydrosheds", "as_con_3s.zip").replace(chr(92), "/") + "/as_con_3s.tif"

# Target cell sizes (x, y) in metres, from the original rasters.
CELL = {
    "slope": (88.0, 91.4),
    "soil": (220.2, 228.5),
    "population": (880.9, 912.3),
}

SOIL_LEGEND = ("255:NODATA, 1:Cl, 2:SiCl, 3:SaCl, 4:ClLo, 5:SiClLo, 6:SaClLo, "
               "7:Lo, 8:SiLo, 9:SaLo, 10:Si, 11:LoSa, 12:Sa")

BACKUP_NAMES = ("rainfall", "slope", "soil_texture", "lulc", "population")


# --------------------------------------------------------------------------
def load_boundary(path):
    import geopandas as gpd
    gdf = gpd.read_file(path)
    if gdf.crs is None:
        gdf = gdf.set_crs(WGS)
    return gdf.to_crs(WGS)


def utm_grid(bnd, cell):
    """Grid (transform, shape, buffered polygons) covering the boundary + 1 cell."""
    g = bnd.to_crs(UTM)
    poly = g.geometry.buffer(max(cell))
    minx, miny, maxx, maxy = poly.total_bounds
    cols = int(math.ceil((maxx - minx) / cell[0]))
    rows = int(math.ceil((maxy - miny) / cell[1]))
    tr = from_origin(minx, maxy, cell[0], cell[1])
    return tr, (rows, cols), list(poly)


def polygon_mask(geoms, shape, transform):
    return rasterize([(g, 1) for g in geoms], out_shape=shape, transform=transform,
                     fill=0, dtype="uint8", all_touched=True).astype(bool)


def read_window(src, bounds_wgs, margin_deg):
    """Read a window (boundary bounds + margin) from a lat-long source."""
    minx, miny, maxx, maxy = bounds_wgs
    win = from_bounds(minx - margin_deg, miny - margin_deg,
                      maxx + margin_deg, maxy + margin_deg, src.transform)
    win = win.round_offsets(op="floor").round_lengths(op="ceil")
    win = win.intersection(Window(0, 0, src.width, src.height))
    data = src.read(1, window=win)
    return data, src.window_transform(win)


def write(path, arr, transform, crs, nodata, tags=None):
    prof = dict(driver="GTiff", count=1, height=arr.shape[0], width=arr.shape[1],
                dtype=arr.dtype.name, crs=crs, transform=transform, nodata=nodata,
                compress="deflate")
    with rasterio.open(path, "w", **prof) as dst:
        dst.write(arr, 1)
        if tags:
            dst.update_tags(**tags)


def summary(path):
    with rasterio.open(path) as s:
        a = s.read(1).astype("float64")
        v = a[(a != s.nodata) & np.isfinite(a)]
        print(f"  {os.path.basename(path)}: {s.width} x {s.height}, cell "
              f"{s.res[0]:.4g} x {s.res[1]:.4g}, {s.crs}, {s.dtypes[0]}, "
              f"nodata {s.nodata}, min {v.min():.4g} max {v.max():.4g} "
              f"mean {v.mean():.4g} (n={v.size})")


# --------------------------------------------------------------------------
def horn_slope_degrees(z, dx, dy):
    """Slope in degrees by Horn's method; z has NaN for missing cells.

    Edge cells of the array (no full 3x3 neighbourhood) and cells with any NaN
    neighbour are NaN. Row index increases southwards, as in gdaldem.
    """
    a = z[:-2, :-2]; b = z[:-2, 1:-1]; c = z[:-2, 2:]
    d = z[1:-1, :-2];                   f = z[1:-1, 2:]
    g = z[2:, :-2];  h = z[2:, 1:-1];  i = z[2:, 2:]
    dzdx = ((c + 2 * f + i) - (a + 2 * d + g)) / (8.0 * dx)
    dzdy = ((g + 2 * h + i) - (a + 2 * b + c)) / (8.0 * dy)
    s = np.degrees(np.arctan(np.hypot(dzdx, dzdy)))
    out = np.full(z.shape, np.nan)
    out[1:-1, 1:-1] = s
    return out


def build_slope(bnd, dem_path, out_path):
    cell = CELL["slope"]
    tr, shape, geoms = utm_grid(bnd, cell)
    # pad the grid by 2 cells so edge cells of the district have neighbours
    pad = 2
    ptr = tr * rasterio.Affine.translation(-pad, -pad)
    pshape = (shape[0] + 2 * pad, shape[1] + 2 * pad)

    with rasterio.open(dem_path) as src:
        # window in lat-long covering the padded UTM grid
        b = rasterio.transform.array_bounds(pshape[0], pshape[1], ptr)
        wb = transform_bounds(UTM, WGS, *b)
        data, wtr = read_window(src, wb, 0.01)
        src_nodata = src.nodata
    dem = data.astype("float32")
    dem[data == src_nodata] = np.nan

    dst = np.full(pshape, np.nan, dtype="float32")
    reproject(dem, dst, src_transform=wtr, src_crs=WGS, src_nodata=np.nan,
              dst_transform=ptr, dst_crs=UTM, dst_nodata=np.nan,
              resampling=Resampling.bilinear)
    slope = horn_slope_degrees(dst.astype("float64"), cell[0], cell[1])
    slope = slope[pad:-pad, pad:-pad]

    mask = polygon_mask(geoms, shape, tr)
    out = np.where(mask & np.isfinite(slope), slope, -9999.0).astype("float32")
    write(out_path, out, tr, UTM, -9999.0, {
        "SOURCE": "HydroSHEDS v1 3-arcsec conditioned DEM (as_con_3s)",
        "METHOD": "bilinear reprojection to EPSG:32644, then Horn slope, z-factor 1",
        "UNITS": "degrees"})


def build_resampled(bnd, src_path, key, out_path, resampling, dtype, nodata, tags):
    cell = CELL[key]
    tr, shape, geoms = utm_grid(bnd, cell)
    with rasterio.open(src_path) as src:
        data, wtr = read_window(src, bnd.total_bounds, 0.05)
        src_nodata = src.nodata
        src_crs = src.crs or WGS
    dst = np.full(shape, nodata, dtype=dtype)
    reproject(data, dst, src_transform=wtr, src_crs=src_crs, src_nodata=src_nodata,
              dst_transform=tr, dst_crs=UTM, dst_nodata=nodata, resampling=resampling)
    mask = polygon_mask(geoms, shape, tr)
    dst[~mask] = nodata
    write(out_path, dst, tr, UTM, nodata, tags)
    return dst


def build_soil(bnd, src_path, out_path):
    dst = build_resampled(bnd, src_path, "soil", out_path, Resampling.nearest,
                          "uint8", 255, {
        "SOURCE": "ISRIC SoilGrids250m TEXMHT_M_sl1 (2017-03-10), USDA texture class",
        "RESAMPLING": "nearest", "LEGEND": SOIL_LEGEND})
    codes = sorted(int(c) for c in np.unique(dst) if c != 255)
    print(f"  soil codes present: {codes}")
    import criteria as C
    print("  labels: " + ", ".join(f"{c}={C.SOIL_TEXTURE_LABELS.get(c, '?')}" for c in codes))


def build_population(bnd, src_path, out_path):
    build_resampled(bnd, src_path, "population", out_path, Resampling.bilinear,
                    "float32", -99999.0, {
        "SOURCE": "WorldPop India 2020 population density (1 km)",
        "RESAMPLING": "bilinear", "UNITS": "persons per km2"})


def build_lulc(bnd, src_path, out_path):
    """MODIS land cover: clip with margin, keep EPSG:4326, nearest, uint8, nodata 255."""
    g = bnd.geometry.buffer(0.005)
    with rasterio.open(src_path) as src:
        data, wtr = read_window(src, bnd.total_bounds, 0.01)
        crs = src.crs
        nd = src.nodata
    arr = data.astype("float64")
    bad = ~np.isfinite(arr) | (arr < 0) | (arr > 254)
    if nd is not None:
        bad |= arr == nd
    arr[bad] = 255
    arr = arr.astype("uint8")
    m = polygon_mask(list(g), arr.shape, wtr)
    arr[~m] = 255
    write(out_path, arr, wtr, crs, 255, {"SOURCE": "MODIS MCD12Q1 LC_Type1",
                                         "RESAMPLING": "nearest"})


def build_rain(chirps_dir, data_dir):
    import glob
    for f in sorted(glob.glob(os.path.join(chirps_dir, "chirps-v3.0.*.tif"))):
        dst = os.path.join(data_dir, os.path.basename(f))
        if not os.path.exists(dst):
            shutil.copy2(f, dst)
    import build_rainfall
    argv = sys.argv
    sys.argv = ["build_rainfall.py", "--source-dir", data_dir,
                "--pattern", "chirps-v3.0.*.tif",
                "--boundary", os.path.join(data_dir, "boundary.geojson"),
                "--out", os.path.join(data_dir, "rainfall.tif")]
    try:
        build_rainfall.main()
    finally:
        sys.argv = argv
    prev = os.path.join(data_dir, "rainfall_previous.tif")
    if os.path.exists(prev):
        os.remove(prev)  # the superseded copy is already in --backup-dir


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data-dir", default=os.path.join(ROOT, "data"))
    ap.add_argument("--chirps-dir", default=os.path.join(SRC, "chirps"))
    ap.add_argument("--dem", default=DEFAULT_DEM)
    ap.add_argument("--soil", default=os.path.join(SRC, "soilgrids", "TEXMHT_M_sl1_250m_ll.tif"))
    ap.add_argument("--population", default=os.path.join(SRC, "worldpop", "ind_pd_2020_1km.tif"))
    ap.add_argument("--lulc", default=None, help="optional MODIS land-cover GeoTIFF")
    ap.add_argument("--backup-dir", default=os.path.join(SRC, "grid_copies"),
                    help="where the current data/*.tif are saved before the first rebuild")
    ap.add_argument("--only", nargs="+", choices=["rainfall", "slope", "soil", "population", "lulc"])
    args = ap.parse_args()

    data = args.data_dir
    bnd = load_boundary(os.path.join(data, "boundary.geojson"))

    os.makedirs(args.backup_dir, exist_ok=True)
    for n in BACKUP_NAMES:
        src, dst = os.path.join(data, n + ".tif"), os.path.join(args.backup_dir, n + ".tif")
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)
            print(f"saved {src} -> {dst}")

    want = set(args.only) if args.only else {"rainfall", "slope", "soil", "population"}
    if args.lulc:
        want.add("lulc")
    elif args.only and "lulc" in args.only:
        raise SystemExit("--lulc PATH is required to build lulc")

    if "rainfall" in want:
        print("rainfall"); build_rain(args.chirps_dir, data); summary(os.path.join(data, "rainfall.tif"))
    if "slope" in want:
        print("slope"); build_slope(bnd, args.dem, os.path.join(data, "slope.tif")); summary(os.path.join(data, "slope.tif"))
    if "soil" in want:
        print("soil"); build_soil(bnd, args.soil, os.path.join(data, "soil_texture.tif")); summary(os.path.join(data, "soil_texture.tif"))
    if "population" in want:
        print("population"); build_population(bnd, args.population, os.path.join(data, "population.tif")); summary(os.path.join(data, "population.tif"))
    if "lulc" in want:
        print("lulc"); build_lulc(bnd, args.lulc, os.path.join(data, "lulc.tif")); summary(os.path.join(data, "lulc.tif"))


if __name__ == "__main__":
    main()
