# data/ restored from analysis-grid copies

The rasters in this folder named rainfall.tif, slope.tif, soil_texture.tif,
lulc.tif and population.tif were restored by tools/restore_grid_layers.py from
outputs/figures/qgis/inputs/raw_*.tif after the original native-resolution files
were lost (laptop SSD wiped, Dec 2026). They reproduce the baseline map exactly but
are not byte-identical to the originals for every downstream number. See the
docstring of tools/restore_grid_layers.py. Rebuild the native rasters from source
(docs/METHODOLOGY.md names each product) to retire this note.
