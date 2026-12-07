# 06: Implementation

- **Code excerpts:** copied verbatim from `main` at commit `b7e8afe`, with the line
  numbers shown, at most 25 lines per algorithm.
- **Pseudo-code:** written from that code; it describes what the code does, not a
  textbook version.
- **Technologies:** see `02_tech_stack.md`.

## 1. Common grid and district mask

`gis_analysis._make_common_grid` (lines 71–89) and `_rasterize_boundary` (147–162).

`gis_analysis.py`, lines 75–89:

```python
    minx, miny, maxx, maxy = bounds
    dx = maxx - minx
    dy = maxy - miny
    if dx <= 0 or dy <= 0:
        width = height = min(max_grid_size, 200)
    else:
        if dx >= dy:
            width = max_grid_size
            height = max(1, int(round(max_grid_size * (dy / dx))))
        else:
            height = max_grid_size
            width = max(1, int(round(max_grid_size * (dx / dy))))

    transform = from_bounds(minx, miny, maxx, maxy, width, height)
    return (height, width), transform
```
`gis_analysis.py`, lines 153–160:

```python
    try:
        geoms = [(geom, 1) for geom in boundary_gdf.geometry
                 if geom is not None and not geom.is_empty]
        if not geoms:
            return None
        mask = rasterize(geoms, out_shape=out_shape, transform=out_transform,
                         fill=0, dtype="uint8", all_touched=True)
        return mask.astype(bool)
```

Pseudo-code:
1. Read the district polygon's bounding box (minx, miny, maxx, maxy).
2. Let the longer side of the box get 450 cells (`max_grid_size`).
3. Give the shorter side round(450 × shorter / longer) cells (gives 450 rows × 422 columns).
4. Build an affine transform mapping the box onto that many rows and columns.
5. Burn the polygon into the grid, marking every cell it touches as 1.
6. Return the grid shape, the transform and the boolean district mask.

## 2. Reprojection onto the grid

`gis_analysis._load_raster_to_grid` (lines 115–144). Called per raster with `bilinear`
for slope, rainfall and population, and `nearest` for soil and land cover
(`gis_analysis.py:692-699`).

`gis_analysis.py`, lines 128–144:

```python
    with rasterio.open(tif_path) as src:
        dst = np.full(dst_shape, np.nan, dtype=np.float32)
        src_crs = src.crs if src.crs is not None else dst_crs
        reproject(
            source=rasterio.band(src, band),
            destination=dst,
            src_transform=src.transform,
            src_crs=src_crs,
            src_nodata=src.nodata,
            dst_transform=dst_transform,
            dst_crs=dst_crs,
            dst_nodata=np.nan,
            resampling=resampling_method,
        )
        profile = src.profile

    return np.array(dst, dtype=float), dst_transform, profile
```

Pseudo-code:
1. Open the source raster and read its CRS, transform and NoData value.
2. Create an empty target array of the grid's shape, filled with "missing".
3. Warp the source onto the target grid in EPSG:4326 using the chosen resampling:
   averaging neighbours for continuous data, nearest cell for class codes.
4. Treat the source NoData as missing in the target.
5. Return the target array.

## 3. Gap filling inside the district

`gis_analysis._fill_nearest` (lines 230–263).

`gis_analysis.py`, lines 245–263:

```python
        return data, 0
    gaps = domain & np.isnan(data)
    n_gaps = int(gaps.sum())
    if n_gaps == 0:
        return data, 0

    try:
        from scipy.ndimage import distance_transform_edt
    except ImportError:
        return data, 0

    valid = ~np.isnan(data)
    if not valid.any():
        return data, 0

    _dist, (iy, ix) = distance_transform_edt(~valid, return_indices=True)
    filled = data.copy()
    filled[gaps] = data[iy[gaps], ix[gaps]]
    return filled, n_gaps
```

Pseudo-code:
1. Find gap cells: inside the district mask but missing.
2. If there are none, return the layer unchanged.
3. Compute, for every cell, the nearest cell holding a valid value (exact Euclidean
   distance transform).
4. Copy that nearest valid value into each gap cell.
5. Return the filled layer and the number of cells filled.

## 4. Drainage density

`gis_analysis._river_length_grid` (lines 266–315) and `_drainage_density` (318–330).

`gis_analysis.py`, lines 309–315:

```python
    rows = np.asarray(rows)
    cols = np.asarray(cols)
    inside = (rows >= 0) & (rows < out_shape[0]) & (cols >= 0) & (cols < out_shape[1])

    grid = np.zeros(out_shape, dtype=np.float64)
    np.add.at(grid, (rows[inside], cols[inside]), lengths[inside])
    return grid
```
`gis_analysis.py`, lines 321–330:

```python
    from scipy.ndimage import convolve

    ry = max(1, int(round(radius_km / dy_km)))
    rx = max(1, int(round(radius_km / dx_km)))
    yy, xx = np.mgrid[-ry:ry + 1, -rx:rx + 1]
    kernel = (((yy * dy_km) ** 2 + (xx * dx_km) ** 2) <= radius_km ** 2).astype(np.float64)

    window_km2 = kernel.sum() * dy_km * dx_km
    total_length = convolve(length_grid, kernel, mode="constant", cval=0.0)
    return (total_length / window_km2).astype(np.float32)
```

Pseudo-code:
1. Project the river lines to metres and split them into segments of about 100 m.
2. For each segment, compute its true length in km from the latitude-corrected degree
   lengths.
3. Find the grid cell holding each segment's midpoint, and add the length to that cell.
4. Build a circular window of 2.5 km radius in cells, using the true cell height and width.
5. Sum the channel length inside the window around every cell (convolution).
6. Divide by the window's true area (about 20 km²) to get km/km².

## 5. Settlement distance

`gis_analysis._distance_km` (lines 210–227), called from `build_criteria_stack`
(780–792).

`gis_analysis.py`, lines 216–227:

```python
    if not np.any(source_mask):
        return None

    try:
        from scipy.ndimage import distance_transform_edt
        return np.asarray(
            distance_transform_edt(~source_mask, sampling=(dy_km, dx_km)),
            dtype=np.float32,
        )
    except ImportError:
        mean_px_km = (dy_km + dx_km) / 2.0
        return _distance_transform_chamfer(source_mask) * np.float32(mean_px_km)
```
`gis_analysis.py`, lines 780–790:

```python
    if 'population' in raw_rasters:
        pop = raw_rasters['population']
        settlement_mask = np.nan_to_num(pop, nan=0.0) >= C.SETTLEMENT_DENSITY_THRESHOLD
        settlement_distance_km = _distance_km(settlement_mask, dy_km, dx_km)
        if settlement_distance_km is None:
            notes.append(
                f"⚠️ No pixel reaches {C.SETTLEMENT_DENSITY_THRESHOLD:.0f} people/km² — "
                "settlement criterion excluded"
            )
        else:
            score = C.score_settlement_distance(settlement_distance_km)
```

Pseudo-code:
1. Mark settlement cells: population density ≥ 400 persons/km².
2. If no cell qualifies, drop the criterion.
3. For every cell, compute the Euclidean distance to the nearest settlement cell, using
   the true cell height and width so the result is in km.
4. Score the distance with the moderate-optimal curve (section 6d).
5. Keep missing population cells missing.

## 6. Scoring functions (`criteria.py`)

### 6a. Anchored ramp: slope and drainage density

`score_ramp` (lines 414–422). `score_slope` and `score_drainage_density` call it with
`SLOPE_RAMP_DEG` and `DRAINAGE_DENSITY_RAMP`.

`criteria.py`, lines 414–422:

```python
def score_ramp(data: np.ndarray, anchors) -> np.ndarray:
    """Score a continuous raster by linear interpolation between (value, score)
    anchors. Anchor values must be ascending. NaN in, NaN out."""
    xs = [float(a[0]) for a in anchors]
    ys = [float(a[1]) for a in anchors]
    out = np.interp(data, xs, ys, left=ys[0], right=ys[-1])
    out = np.asarray(out, dtype=np.float32)
    out[np.isnan(data)] = np.nan
    return out
```

Pseudo-code:
1. Take the list of (value, score) anchors, in ascending order of value.
2. For each cell, find the two anchors around its value and interpolate the score
   linearly.
3. Values below the first anchor get the first score; above the last, the last score.
4. Missing in, missing out.

### 6b. Class lookup: soil texture and land cover

`score_categorical` (lines 340–357), with `SOIL_TEXTURE_SCORES` and `LULC_SCORES`.

`criteria.py`, lines 340–357:

```python
def score_categorical(data: np.ndarray, table: dict, default: float) -> np.ndarray:
    """Score a categorical raster via an explicit {class_code: score} lookup.

    Values are rounded to the nearest integer first, because reprojection can
    introduce tiny floating-point drift on class codes. Codes absent from the
    table receive `default`. NaN in, NaN out.
    """
    out = np.full(data.shape, np.nan, dtype=np.float32)
    valid = ~np.isnan(data)
    if not valid.any():
        return out

    codes = np.rint(data[valid]).astype(np.int32)
    scores = np.full(codes.shape, default, dtype=np.float32)
    for code, score in table.items():
        scores[codes == int(code)] = score
    out[valid] = scores
    return out
```

Pseudo-code:
1. Round each valid cell to the nearest integer class code.
2. Start every cell at the default score (0.30).
3. For each (code, score) in the table, give cells with that code its score.
4. Missing in, missing out.

### 6c. Percentile rank: rainfall

`score_percentile_benefit` (lines 425–442), applied to rainfall masked to the district.

`criteria.py`, lines 425–442:

```python
def score_percentile_benefit(data: np.ndarray, floor: float = RAINFALL_FLOOR) -> np.ndarray:
    """Continuous benefit score from within-district percentile rank.

    The lowest value scores `floor`, the highest scores 1.0, everything in
    between scales linearly with its rank. NaN in, NaN out.
    """
    out = np.full(data.shape, np.nan, dtype=np.float32)
    valid = ~np.isnan(data)
    if not valid.any():
        return out

    values = data[valid]
    order = np.argsort(values, kind="stable")
    ranks = np.empty(len(values), dtype=np.float32)
    ranks[order] = np.arange(len(values), dtype=np.float32)
    pct = ranks / max(1, len(values) - 1)
    out[valid] = floor + (1.0 - floor) * pct
    return out
```

Pseudo-code:
1. Take the valid (in-district) rainfall values.
2. Sort them, giving the lowest rank 0 and the highest rank m − 1 (ties ordered stably).
3. Score = 0.20 + 0.80 × rank / (m − 1).
4. Cells outside the district stay missing.

### 6d. Moderate-optimal: settlement distance

`moderate_optimal` (lines 383–411), with peak 1–5 km, fall-off 10 km, 0.05 at zero and a
0.10 floor.

`criteria.py`, lines 400–411:

```python
    NaN in, NaN out.
    """
    centre = (float(peak_lo) + float(peak_hi)) / 2.0
    xs = [0.0, float(peak_lo), centre, float(peak_hi),
          float(peak_hi) + float(falloff_km)]
    ys = [float(score_at_zero), float(band_edge), 1.0, float(band_edge),
          float(floor)]

    out = np.interp(distance_km, xs, ys, left=score_at_zero, right=floor)
    out = np.asarray(out, dtype=np.float32)
    out[np.isnan(distance_km)] = np.nan
    return out
```

Pseudo-code:
1. Set five anchor points: 0 km → 0.05; 1 km → 0.97; 3 km (band centre) → 1.00;
   5 km → 0.97; 15 km → 0.10.
2. Interpolate linearly between them.
3. Beyond 15 km, use the floor of 0.10.
4. Missing in, missing out.

## 7. AHP weights and consistency ratio

`ahp.AHPEngine.calculate_weights` and `_calculate_consistency_ratio` (lines 95–117).

`ahp.py`, lines 95–117:

```python
    def calculate_weights(self, matrix=None):
        """Return ({criterion: weight}, consistency_ratio).

        Weights are the normalised geometric mean of each row of the pairwise
        matrix — the standard AHP priority vector. Pass `matrix` to score an
        edited or scenario matrix instead of the baseline.
        """
        m = self.matrix if matrix is None else np.asarray(matrix, dtype=float)
        geometric_means = np.prod(m, axis=1) ** (1.0 / self.n)
        weights = geometric_means / geometric_means.sum()

        consistency_ratio = self._calculate_consistency_ratio(weights, m)
        return dict(zip(self.criteria, weights)), consistency_ratio

    def _calculate_consistency_ratio(self, weights, matrix=None):
        """CR = CI / RI, where CI = (lambda_max - n) / (n - 1)."""
        m = self.matrix if matrix is None else matrix
        weighted_sum = m @ weights
        lambda_max = float((weighted_sum / weights).mean())

        CI = (lambda_max - self.n) / (self.n - 1)
        RI = self.RANDOM_INDEX.get(self.n, 1.49)
        return CI / RI if RI > 0 else 0.0
```

Pseudo-code:
1. Take the 6 × 6 reciprocal pairwise matrix A.
2. For each row, the geometric mean = (product of the row's entries)^(1/6).
3. Weights = each geometric mean ÷ the sum of all geometric means.
4. Compute A × weights; divide each element by the matching weight; λmax = the mean.
5. CI = (λmax − 6) / 5.
6. CR = CI / RI, with RI = 1.24 for six criteria.
7. Accept the matrix if CR < 0.10.

## 8. Fuzzy-AHP (Buckley's geometric mean)

`algorithms._to_tfn` (lines 132–166) and `fuzzy_ahp_weights` (169–195).

`algorithms.py`, lines 152–163:

```python
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            a = m[i, j]
            if a >= 1.0:
                lower[i, j] = max(SAATY_MIN, a - delta)
                upper[i, j] = min(SAATY_MAX, a + delta)
            else:
                inv = 1.0 / a
                lo = max(SAATY_MIN, inv - delta)
                hi = min(SAATY_MAX, inv + delta)
```
`algorithms.py`, lines 183–195:

```python

    r_l = np.prod(lower, axis=1) ** (1.0 / n)
    r_m = np.prod(mid, axis=1) ** (1.0 / n)
    r_u = np.prod(upper, axis=1) ** (1.0 / n)

    # Fuzzy division: (l, m, u) / (Σu, Σm, Σl)
    w_l = r_l / r_u.sum()
    w_m = r_m / r_m.sum()
    w_u = r_u / r_l.sum()

    centroid = (w_l + w_m + w_u) / 3.0
    weights = centroid / centroid.sum()
    return dict(zip(criteria, weights))
```

Pseudo-code:
1. For each judgement a ≥ 1, make a triangle (a − 1, a, a + 1), clipped to [1, 9].
2. For a judgement below 1, build the triangle of its inverse the same way, then invert
   and swap its ends.
3. Per row, take the geometric mean of the lower values, the middle values and the upper
   values.
4. Fuzzy weight = (lower ÷ sum of uppers, middle ÷ sum of middles, upper ÷ sum of lowers).
5. Defuzzify each weight as the average of its three values (centroid).
6. Normalise so the weights add to 1.

## 9. WLC with the coverage gate

`gis_analysis._weighted_overlay` (lines 337–367). `algorithms.aggregate_wlc` (37–60) is the
same calculation, registered for algorithm selection.

`gis_analysis.py`, lines 348–367:

```python
    shape = next(iter(raster_dict.values())).shape
    weighted_sum = np.zeros(shape, dtype=np.float32)
    weight_sum = np.zeros(shape, dtype=np.float32)

    total_weight = sum(float(weights.get(k, 0.0)) for k in raster_dict)

    for criterion, raster in raster_dict.items():
        w = float(weights.get(criterion, 0.0))
        if w <= 0:
            continue
        valid = ~np.isnan(raster)
        weighted_sum[valid] += raster[valid].astype(np.float32) * w
        weight_sum[valid] += w

    coverage = weight_sum / total_weight if total_weight > 0 else weight_sum

    out = np.full(shape, np.nan, dtype=np.float32)
    usable = (weight_sum > 0) & (coverage >= C.MIN_WEIGHT_COVERAGE)
    out[usable] = weighted_sum[usable] / weight_sum[usable]
    return out, coverage
```

Pseudo-code:
1. Start a weighted sum and a weight sum of zero for every cell.
2. For each criterion with positive weight, where the cell has data: add weight × score
   to the weighted sum, and the weight to the weight sum.
3. Coverage = weight sum ÷ total weight of all criteria.
4. Score only cells with coverage ≥ 0.80.
5. Suitability = weighted sum ÷ weight sum, which renormalises over the criteria present.
6. All other cells are missing.

## 10. TOPSIS

`algorithms.aggregate_topsis` (lines 63–115).

`algorithms.py`, lines 94–115:

```python
        weight_sum[valid] += w
        present[criterion] = (raster, w, valid)

    coverage = weight_sum / total if total > 0 else weight_sum
    usable = (weight_sum > 0) & (coverage >= C.MIN_WEIGHT_COVERAGE)

    for _criterion, (raster, w, valid) in present.items():
        # Renormalise this criterion's weight by the weight actually present.
        sel = valid & usable
        wr = np.zeros(shape, dtype=np.float64)
        wr[sel] = w / weight_sum[sel]
        r = np.nan_to_num(raster, nan=0.0).astype(np.float64)
        d_best_sq[sel] += (wr[sel] ** 2) * (1.0 - r[sel]) ** 2
        d_worst_sq[sel] += (wr[sel] ** 2) * (r[sel] ** 2)

    out = np.full(shape, np.nan, dtype=np.float32)
    d_best = np.sqrt(d_best_sq[usable])
    d_worst = np.sqrt(d_worst_sq[usable])
    denom = d_best + d_worst
    closeness = np.where(denom > 0, d_worst / np.where(denom > 0, denom, 1.0), 0.0)
    out[usable] = closeness.astype(np.float32)
    return out
```

Pseudo-code:
1. Compute the weight sum and coverage per cell as in WLC, and keep cells with
   coverage ≥ 0.80.
2. For each criterion, renormalise its weight at each cell: w′ = w ÷ weight sum there.
3. Distance to the ideal: d⁺ = √Σ w′²(1 − r)², with the ideal score 1 for every criterion.
4. Distance to the worst: d⁻ = √Σ w′² r², with the worst score 0.
5. Closeness C = d⁻ ÷ (d⁺ + d⁻); if both are 0, C = 0.
6. The ideals are fixed at 1 and 0, not taken from the data's best and worst cells.

## 11. Classification

`gis_analysis._classify_suitability` (lines 370–390), and `_area_statistics` (393–426) for
the areas.

`gis_analysis.py`, lines 376–390:

```python
    valid = suitability[~np.isnan(suitability)]
    if len(valid) == 0:
        return np.full_like(suitability, np.nan)

    if C.CLASSIFICATION_MODE == "percentile":
        low_thresh = np.percentile(valid, 33)
        high_thresh = np.percentile(valid, 67)
    else:
        low_thresh, high_thresh = C.SUITABILITY_THRESHOLDS

    classified = np.full_like(suitability, np.nan)
    classified[suitability <= low_thresh] = 1
    classified[(suitability > low_thresh) & (suitability <= high_thresh)] = 2
    classified[suitability > high_thresh] = 3
    return classified
```

Pseudo-code:
1. Use the fixed thresholds 0.65 and 0.85 (or terciles, if the mode is set to
   "percentile", which is not used).
2. Low = score ≤ 0.65; Medium = 0.65 < score ≤ 0.85; High = score > 0.85.
3. For areas, give each grid row its true cell area, from the latitude-corrected width
   × height.
4. Sum the cell areas per class; share = class area ÷ district area.

## 12. Candidate extraction with 5 km separation

`gis_analysis._extract_top_locations` (lines 516–644) and `_rank_by_score` (501–513).

`gis_analysis.py`, lines 559–574:

```python
    picked = []
    for r0, r1 in zip(row_edges[:-1], row_edges[1:]):
        for c0, c1 in zip(col_edges[:-1], col_edges[1:]):
            sub_mask = high_mask[r0:r1, c0:c1]
            if not np.any(sub_mask):
                continue
            masked = np.where(sub_mask, ranker[r0:r1, c0:c1], np.nan)
            if np.all(np.isnan(masked)):
                continue
            flat_idx = np.nanargmax(masked)
            rr, cc = np.unravel_index(flat_idx, masked.shape)
            row, col = int(r0 + rr), int(c0 + cc)
            score = float(suitability[row, col])
            if np.isnan(score):
                continue
            picked.append((row, col, score, float(ranker[row, col])))
```
`gis_analysis.py`, lines 591–597:

```python
        lon, lat = rasterio.transform.xy(transform, row, col)
        lon, lat = float(lon), float(lat)
        if any(_haversine_km(lon, lat, p[0], p[1]) < DEFAULT_MIN_SEPARATION_KM
               for p in selected):
            continue
        used.add((row, col))
        selected.append((lon, lat))
```

Pseudo-code:
1. Ranking value = score + 0.001 × tie-break raster. The tie-break uses drainage density
   and settlement distance ranks.
2. Split the grid into 5 × 5 tiles. In each tile, take the High cell with the best
   ranking value.
3. Sort these tile winners by ranking value. Accept each one unless it lies within 5 km
   of a site already accepted.
4. If fewer than 25 sites result, take the remaining High cells from best to worst
   (with a tiny deterministic jitter) and accept each that is 5 km from all accepted
   sites.
5. Stop at 25 sites.
6. Renumber the accepted sites 1–25 by score, descending.

## 13. Borda consensus

`consensus.consensus_sites` (lines 87–164) and `agreement_raster` (171–182).

`consensus.py`, lines 107–118:

```python
    entries = []
    for label, result in variants.items():
        sites = (result.get("top_locations_details") or [])[:top_n]
        n = len(sites)
        for s in sites:
            entries.append({
                "variant": label,
                "lon": float(s["lon"]), "lat": float(s["lat"]),
                "score": float(s["suitability_score"]),
                "rank": int(s["rank"]),
                "borda": n - int(s["rank"]) + 1,
                "raw": s.get("raw_values", {}),
```
`consensus.py`, lines 161–164:

```python
    out.sort(key=lambda d: (-d["borda"], -d["n_variants"], -d["best_score"]))
    for i, d in enumerate(out, start=1):
        d["consensus_rank"] = i
    return out
```

Pseudo-code:
1. For each variant (algorithm or scenario), take its top 25 sites. A site at rank r of
   N earns N − r + 1 points.
2. Sort all sites from all variants by score, best first.
3. Put each site into the first cluster within 2 km that doesn't already hold a site
   from the same variant; otherwise start a new cluster.
4. For each cluster: Borda score = the sum of its members' points. A variant that didn't
   select it contributes 0.
5. Record how many variants selected it and whether that is all of them (unanimous).
6. Rank clusters by Borda score, then by agreement count, then by best score.
7. Agreement raster: for each cell, count the variants that class it High.

## 14. One-way sensitivity (±20%)

`sensitivity.perturb_weights` (lines 39–56) and `one_way_sensitivity` (87–143).

`sensitivity.py`, lines 100–118:

```python
    runs = []
    for criterion in sorted(base_weights, key=lambda k: -base_weights[k]):
        for direction, factor in (("−", 1.0 - delta), ("+", 1.0 + delta)):
            w = perturb_weights(base_weights, criterion, factor)
            res = score_stack(stack, w, extract_sites=False, top_n=top_n)
            sites = res["top_locations_details"][:top_n]
            high = class_share_pct(res, "High")

            pairs, retained = _match_sites(base_sites, sites, match_km)
            max_shift = max((abs(a - b) for a, b in pairs), default=0)

            runs.append({
                "criterion": criterion,
                "direction": direction,
                "weight_from": round(base_weights[criterion], 3),
                "weight_to": round(w[criterion], 3),
                "retained": retained,
                "retained_pct": round(100.0 * retained / max(1, len(base_sites)), 1),
                "max_rank_shift": max_shift,
```

Pseudo-code:
1. Score the baseline weights and keep its top 10 sites and High share.
2. For each criterion and each direction (× 0.8 and × 1.2):
   1. Scale that weight; rescale the others so all add to 1.
   2. Re-score the cached stack.
   3. Match the new top 10 to the baseline's within 2 km. Count the sites retained and
      the largest rank shift.
   4. Record the change in High share, computed from unrounded shares.
3. Report the mean and worst retention, the maximum rank shift, and each criterion's
   mean absolute change in High share.

## 15. Map removal

`sensitivity.map_removal_sensitivity` (lines 150–216).

`sensitivity.py`, lines 180–200:

```python
    base_high = class_share_pct(base, "High")   # unrounded; see above
    valid = ~np.isnan(V)

    rows = []
    for criterion in sorted(base_weights, key=lambda k: -base_weights[k]):
        reduced = {k: (0.0 if k == criterion else v) for k, v in base_weights.items()}
        total = sum(reduced.values())
        if total <= 0:
            continue
        reduced = {k: v / total for k, v in reduced.items()}

        res = score_stack(stack, reduced, extract_sites=False, top_n=top_n)
        Vp = res["suitability_raster"]
        both = valid & ~np.isnan(Vp)

        abs_diff = np.abs(V[both] - Vp[both])
        nonzero = V[both] > 0
        rel = 100.0 * abs_diff[nonzero] / V[both][nonzero]

        sites = res["top_locations_details"][:top_n]
        _pairs, retained = _match_sites(base_sites, sites, match_km)
```

Pseudo-code:
1. Score the baseline surface V and keep its top 10 sites.
2. For each criterion:
   1. Set its weight to 0 and renormalise the rest.
   2. Re-score to get V′.
   3. Index S = mean over cells of |V − V′| ÷ V × 100, plus the maximum and the mean
      absolute change.
   4. Count the baseline top-10 sites still selected (2 km match) and the new High share.
3. Sort the criteria by S.

## 16. Level contribution and Pratt variance share

`sensitivity.single_parameter_sensitivity` (lines 223–277) and `discrimination_weights`
(284–349).

`sensitivity.py`, lines 256–263:

```python
    for criterion, w in base_weights.items():
        if criterion not in rasters:
            continue
        r = rasters[criterion]
        both = valid & ~np.isnan(r)
        if not both.any():
            continue
        eff = 100.0 * (w * r[both]) / V[both]
```
`sensitivity.py`, lines 326–334:

```python
    v = V[valid]
    sd_v = float(v.std())
    rows = []
    for c in used:
        r = rasters[c][valid]
        w = base_weights[c]
        beta = float(w * r.std() / sd_v) if sd_v > 0 else 0.0
        rho = float(np.corrcoef(r, v)[0, 1])
        pratt = 100.0 * beta * rho
```

Pseudo-code:
1. Score the baseline composite V (AHP + WLC).
2. Level share of criterion i: the mean over cells of 100 × wᵢ rᵢ ÷ V. Compare with
   100 × wᵢ.
3. Variance share: take the cells where V and every criterion have data.
4. βᵢ = wᵢ × sd(rᵢ) ÷ sd(V).
5. Pratt share Pᵢ = 100 × βᵢ × corr(rᵢ, V). The Pᵢ add to 100 because V is an exact
   weighted sum.
6. Report each share and its ratio to the assigned weight.

## 17. SCS Curve Number runoff

`derived_maps.curve_number_grid` (lines 113–136) and `scs_runoff` (139–153).

`derived_maps.py`, lines 123–133:

```python
    hsg_idx = np.full(lulc.shape, HSG_INDEX[DEFAULT_HSG], dtype=int)
    for code, group in HSG_FROM_SOIL.items():
        hsg_idx[soil_codes == code] = HSG_INDEX[group]

    cn = np.full(lulc.shape, float(DEFAULT_CN), dtype=np.float32)
    for code, values in CURVE_NUMBERS.items():
        sel = lulc_codes == code
        if not sel.any():
            continue
        for group, idx in HSG_INDEX.items():
            cn[sel & (hsg_idx == idx)] = values[idx]
```
`derived_maps.py`, lines 146–153:

```python
    with np.errstate(invalid="ignore", divide="ignore"):
        s = 25400.0 / cn - 254.0
        ia = 0.2 * s
        p = np.asarray(rain_mm, dtype=np.float64)
        q = np.where(p > ia, (p - ia) ** 2 / (p + 0.8 * s), 0.0)
    q = np.asarray(q, dtype=np.float32)
    q[np.isnan(cn)] = np.nan
    return q
```

Pseudo-code:
1. Map each soil texture code to a hydrologic soil group (default C if unmapped).
2. Look up the Curve Number for each land-cover class and soil group (TR-55 table);
   unlisted classes get CN 70.
3. S = 25400 ÷ CN − 254; initial abstraction Ia = 0.2 S.
4. For storm depth P = 100 mm: Q = (P − Ia)² ÷ (P + 0.8 S) if P > Ia, otherwise 0.
5. Runoff coefficient = Q ÷ P.

## 18. Validation statistics (`tools/validate_mgnrega.py`)

### 18a. ROC AUC with bootstrap interval (lines 57–73)

`tools/validate_mgnrega.py`, lines 57–73:

```python
def auc(pos, neg):
    """ROC AUC as P(score_presence > score_background), ties counted half."""
    from scipy.stats import rankdata
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    r = rankdata(np.concatenate([pos, neg]))
    n1, n0 = len(pos), len(neg)
    return (r[:n1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def boot_indices(n1, n0, rng):
    """N_BOOT paired resamples: presences and background resampled separately."""
    return [(rng.integers(0, n1, n1), rng.integers(0, n0, n0)) for _ in range(N_BOOT)]


def auc_ci(pos, neg, idx):
    vals = np.array([auc(pos[i], neg[j]) for i, j in idx])
    return auc(pos, neg), np.percentile(vals, 2.5), np.percentile(vals, 97.5), vals
```

Pseudo-code:
1. Rank all presence and background scores together, with ties given average ranks.
2. AUC = (sum of the presence ranks − n₁(n₁ + 1)/2) ÷ (n₁ × n₀), which equals
   P(a work scores above a background cell).
3. Bootstrap: 2,000 times, resample presences and background separately with
   replacement, and recompute the AUC.
4. The 95% interval is the 2.5th and 97.5th percentiles of the bootstrap AUCs.

### 18b. DeLong test for two correlated AUCs (lines 76–94)

`tools/validate_mgnrega.py`, lines 76–94:

```python
def delong(pos_a, neg_a, pos_b, neg_b):
    """DeLong test for two correlated AUCs on the same points (two-sided p)."""
    from scipy.stats import norm, rankdata

    def components(pos, neg):
        m, n = len(pos), len(neg)
        allr = rankdata(np.concatenate([pos, neg]))
        v10 = (allr[:m] - rankdata(pos)) / n
        v01 = 1 - (allr[m:] - rankdata(neg)) / m
        return v10.mean(), v10, v01

    a1, v10a, v01a = components(pos_a, neg_a)
    a2, v10b, v01b = components(pos_b, neg_b)
    s10 = np.cov(np.vstack([v10a, v10b]))
    s01 = np.cov(np.vstack([v01a, v01b]))
    s = s10 / len(pos_a) + s01 / len(neg_a)
    var = s[0, 0] + s[1, 1] - 2 * s[0, 1]
    z = (a1 - a2) / math.sqrt(var) if var > 0 else 0.0
    return a1 - a2, 2 * norm.sf(abs(z))
```

Pseudo-code:
1. For each method, compute each presence's placement value (the share of background it
   beats), and each background cell's.
2. Compute the covariance of these placements between the two methods, for presences and
   for background.
3. Variance of the AUC difference = var₁ + var₂ − 2 cov, from those covariances scaled
   by sample size.
4. z = difference ÷ √variance; two-sided p from the normal distribution.

### 18c. Continuous Boyce index (lines 130–146)

`tools/validate_mgnrega.py`, lines 130–146:

```python
def boyce(pres_scores, all_scores, frac=0.1, steps=101):
    """Continuous Boyce index (Hirzel et al. 2006): moving window of width
    frac x score range; F = P/E with E from all valid district cells;
    Spearman between window mid-points and F."""
    from scipy.stats import spearmanr
    lo, hi = float(np.nanmin(all_scores)), float(np.nanmax(all_scores))
    w = frac * (hi - lo)
    mids, F = [], []
    for start in np.linspace(lo, hi - w, steps):
        e = np.mean((all_scores >= start) & (all_scores <= start + w))
        if e == 0:
            continue
        p = np.mean((pres_scores >= start) & (pres_scores <= start + w))
        mids.append(start + w / 2)
        F.append(p / e)
    rho = spearmanr(mids, F).statistic
    return float(rho), np.array(mids), np.array(F)
```

Pseudo-code:
1. Slide a window of width 10% of the score range across the range, in 101 steps.
2. In each window: P = share of presences inside; E = share of all district cells
   inside.
3. If E > 0, record the window midpoint and F = P ÷ E.
4. Boyce index = Spearman correlation between the midpoints and F.

### 18d. Negative control (lines 542–551)

`tools/validate_mgnrega.py`, lines 542–551:

```python
    # negative control
    s0 = surf[(VARIANTS[0], baseline)]["score"].copy()
    vals = s0[mask]
    perm = s0.copy()
    perm[mask] = _rng().permutation(vals)
    a_neg = auc(ex(perm, pr, pc), ex(perm, bg_r, bg_c))
    say(f"negative control: baseline {VARIANTS[0]} cell values permuted (seed {SEED}): "
        f"AUC {a_neg:.3f}")
    if abs(a_neg - 0.5) > 0.03:
        raise SystemExit(f"negative control failed: AUC {a_neg:.3f} is not close to 0.5")
```

Pseudo-code:
1. Take the baseline scores of the in-district cells.
2. Shuffle them randomly among those cells (seed 42).
3. Compute the AUC of the shuffled surface.
4. Stop with an error unless it lies within 0.03 of 0.5.

## 19. CHIRPS NoData guard

`build_rainfall.read_window` (lines 80–94); `NODATA_CUTOFF = -100.0` (line 46).

`build_rainfall.py`, lines 80–94:

```python
def read_window(path: str, bounds) -> tuple[np.ndarray, object, object]:
    """Read only the district window from a raster; return (data, transform, crs)."""
    minx, miny, maxx, maxy = bounds
    with rasterio.open(path) as src:
        win = from_bounds(minx, miny, maxx, maxy, src.transform)
        win = win.intersection(from_bounds(*src.bounds, src.transform))
        data = src.read(1, window=win).astype("float64")
        tr = window_transform(win, src.transform)
        crs = src.crs
        declared = src.nodata

    data[data <= NODATA_CUTOFF] = np.nan
    if declared is not None:
        data[data == declared] = np.nan
    return data, tr, crs
```

Pseudo-code:
1. Read only the district bounding-box window (plus margin) from each global CHIRPS file.
2. Treat any value ≤ −100 as missing, because CHIRPS uses −9999 without declaring it.
3. Also treat the declared NoData, if any, as missing.
4. Average the 11 annual windows cell by cell to get the mean annual rainfall.

## Bugs fixed that shaped the implementation

Every fix below predates version control.
- **Present from the first commit:** the corrected code is already in the initial commit
  `6a0305b` (3 Oct 2026). For example, `git show 6a0305b:build_rainfall.py` contains
  `NODATA_CUTOFF = -100.0`, and `algorithms.py` contains the additive `FUZZY_DELTA`.
- **Dates:** the date a fix was made comes from `CHANGELOG.md`. No commit isolates a
  single fix.

| Fix | One-line description | Commit | Date and record |
|---|---|---|---|
| CHIRPS NoData guard | CHIRPS uses −9999 without declaring it; values ≤ −100 are now missing (unguarded mean −6,947 mm vs 889.6 mm) | `6a0305b` | 4 Aug 2026, `CHANGELOG.md` 2026-08-04 (a), line 2601; `tools/inspect.py` flags it (line 2245) |
| Nearest-neighbour for class layers | Averaging class codes invents classes (12 and 14 blend to 13, urban); soil and land cover resampled nearest | `6a0305b` | No dated entry; code comment `gis_analysis.py:690-691`; paper §3.2 |
| Soil-legend fix | The re-export lost the legend; codes 1, 4 and 7 relabelled Clay, Clay Loam and Loam from the SoilGrids metadata | `6a0305b` (code); `aa31e8f` (docs and figures, "Soil legend correction…") | 2 Oct 2026, `CHANGELOG.md` 2026-10-02; `docs/SOIL_LEGEND_CORRECTION.md` |
| Fuzzy-AHP spread | Multiplicative spread cancelled and reproduced the crisp weights; additive ±1 Saaty step | `6a0305b` | 12 Aug 2026, `CHANGELOG.md` 2026-08-12 (b), lines 2152–2153 |
| Coverage gate | Edge cells scored from only rainfall and land cover produced 13 of the top 25 sites; a cell now needs ≥ 80% of the weight | `6a0305b` | 29 Jul 2026, `CHANGELOG.md` §F, line 2757 |
| Tie-break | Plateaued scores made site order arbitrary; a 1e-3 continuous tie-break was added (later based on drainage density) | `6a0305b` | 29 Jul 2026, `CHANGELOG.md` §I (line 2787); revised 4 Aug (line 2491) |
| Ramps replace step classes | 973 cells tied at 1.000; interpolated ramps keep the anchors | `6a0305b` | 8 Aug 2026, `CHANGELOG.md` 2026-08-08 (a) |
| Ranks follow score | Ranks followed selection order (rank 22 = 0.948 above rank 13 = 0.866); `_rank_by_score` added | `6a0305b` | 12 Aug 2026, `CHANGELOG.md` 2026-08-12 (e) |
| Read-only matrix | `st.data_editor` buffer is read-only; copy before enforcing reciprocity | `6a0305b` | 12 Aug 2026, `CHANGELOG.md` 2026-08-12 (d); `utils/ui.py:115-118` |
