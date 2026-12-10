# Photo labelling protocol: re-audit (December 2026)

> Fixed on **2026-12-08, before anyone has seen a re-audit photo.** Sections 1–6 are not
> edited after labelling starts. Any later change goes under "Deviations" at the
> bottom, with the date and the reason.

**Labeller A:** [ name ]  **Labeller B:** [ name ]
**Coordinator (holds `key.csv`, does not label):** [ name ]

---

## 1. Why a re-audit

The first audit (240 photos, October 2026, [PHOTO_LABELLING_PROTOCOL.md](PHOTO_LABELLING_PROTOCOL.md))
gave raw agreement 75.8 % and Cohen's kappa 0.459 (6 labels). Its blinding key and the second
labeller's sheet are not available, so that audit cannot be re-run from files. This re-audit
repeats the same design on a **fresh sample** so the labelling step can be reproduced end to
end: sheets, key and code are all kept.

Its results are reported **as they come out**, next to the first audit's, whether they agree or
not. They are not tuned toward the first audit's numbers.

## 2. Sample

- Source: `data/interim/mgnrega_all.parquet` (82,289 accepted geotags, observer names dropped).
- 30 records from each category segment WC, WH, RS, DP, IF, LD, FP, plus 30 from IF/IAY as a
  check: 240 photos. Each group is split across stages 0 and 3 in proportion to its pool.
- Draw: `python -P tools/build_reaudit.py --seed 20261208`. A record whose photo cannot be
  downloaded is replaced by the next record of the same group and stage, and listed.
- Photos are re-encoded so they carry no GPS or time metadata. IDs `R001`–`R240` are random.
  The viewer shows them in a different random order.

## 3. Labels

Allowed labels: `storage`, `recharge`, `well`, `catchment`, `other`, `unclear`.

The six labels and their meaning are the same as in the first audit. In the first audit,
labellers found the boundaries between labels hard to apply, especially `catchment` vs
`storage` and `catchment` vs `other`. So the definitions below were made more precise
**before any re-audit photo was seen**. They add visual cues, a fixed decision order and
tie-breakers. They don't change which labels count as positive (§4).

### 3.1 Decision order

Go down the list and stop at the **first** "yes". Label what the photo **shows**, not what
the work was meant to be.

1. **Can you see the work itself?** Not if the photo is blurred, dark, only people, only a
   signboard, or a close-up with no surroundings. If not, `unclear`.
2. **Is there open water held back, or a structure built to hold it** (a basin or a wall or
   bank across a stream, even if dry)? If yes, `storage`.
3. **Is there a pit, shaft or trench meant to send rainwater into the ground**, with no basin
   holding open water, or a structure that feeds runoff into a well or borewell? If yes,
   `recharge`.
4. **Is it a structure for drawing water up from the ground** (a well, or a borewell with a
   handpump or platform)? If yes, `well`.
5. **Is the land itself shaped to slow runoff or hold soil**, with the treatment spread along
   a field, slope or gully (bunds, trenches, stone lines, gully plugs, levelling, terraces)?
   If yes, `catchment`.
6. **Anything else visible and identifiable:** `other`.

### 3.2 Definitions

| Label | It IS | Look for | It is NOT |
|---|---|---|---|
| `storage` | A structure that holds surface water in place | A pond, tank or lake; a **farm pond** (a dug basin, roughly square or rectangular, several metres each way, often with a raised earth rim); a **check dam / stop dam / bandhara** (a masonry, concrete or earthen wall across a stream channel, usually knee height or more and spanning the channel); a **percolation tank**; a desilted tank or pond. Dry is fine if the basin or the wall is clearly visible | A narrow trench (→ `catchment`); a small heap of loose stones across a gully (→ `catchment`); a canal or channel carrying water along (→ `other`) |
| `recharge` | A structure that sends rainwater into the ground, without holding an open pool | A **recharge pit or shaft** (a small square or round pit, often lined or filled with boulders, gravel or sand); a **recharge trench filled with stones**; a **filter chamber or pipe feeding runoff into a well or borewell**; a percolation pit beside a field | A household **soak pit** for bathroom or handpump wastewater next to a house (→ `other`); an open pond (→ `storage`); an empty contour trench on a slope (→ `catchment`) |
| `well` | A structure for taking groundwater out | A **dug or open well** (a round or square shaft, often lined, with a parapet wall); a **ring well**; a **borewell or tubewell** with a handpump, motor or concrete platform | A well with a recharge filter or pipe feeding into it (→ `recharge`); an overhead water tank (→ `other`) |
| `catchment` | Treatment of land or slopes, spread over an area, that slows runoff and holds soil | **Field or contour bunds** (low earth or stone ridges along a field or across a slope); **continuous or staggered contour trenches** (long narrow cuts, under about 1 m wide, in rows along a slope); **gully plugs / loose-boulder structures** (small heaps of loose stones or sandbags across a small gully, below knee height); **stone bunds**; **land levelling or terracing**; plantation **on** visible bunds or trenches | A dam wall spanning a stream channel (→ `storage`); a stone-filled pit (→ `recharge`); plantation with no bunds or trenches visible (→ `other`); a road embankment (→ `other`) |
| `other` | Clearly not a water-harvesting, recharge or water-drawing work | House (e.g. IAY), cattle or goat shed, toilet, soak pit for household wastewater, vermicompost or NADEP pit, road, culvert, building, roadside or block plantation, irrigation canal or field channel, overhead tank, any non-water asset | Anything that holds, recharges or draws water, or treats a slope (labels above) |
| `unclear` | The photo can't tell you which label applies | Blurred or dark; only people; only a signboard; a close-up of soil, stones or water with no context; too early in construction to tell; you would be guessing between two labels | A photo that clearly shows one of the works above, even if small or dry |

### 3.3 Tie-breakers for the hard pairs

| If you're unsure between… | Decide by |
|---|---|
| `storage` vs `catchment`: **check dam vs gully plug** | A built wall (masonry, concrete or compacted earth) spanning a stream channel, roughly knee height or more → `storage`. A low heap of **loose** stones or sandbags across a small gully → `catchment` |
| `storage` vs `catchment`: **farm pond vs trench** | A basin several metres long **and** several metres wide → `storage`. A long, narrow cut (under about 1 m wide), usually one of a row along a slope → `catchment` |
| `storage` vs `recharge`: **percolation tank vs recharge pit** | An open basin that can hold a pool → `storage`. A small pit or shaft filled with stones or gravel, or feeding a well → `recharge` |
| `recharge` vs `other`: **recharge pit vs soak pit** | Beside a field, stream, road drain or well, collecting rainwater → `recharge`. Beside a house, bathroom, handpump or toilet, taking wastewater → `other` |
| `catchment` vs `other`: **plantation** | Trees or saplings on visible bunds or trenches → `catchment`. Trees along a road or in a block with no earthwork → `other` |
| `catchment` vs `other`: **bund vs road** | A low ridge along a field edge or slope contour → `catchment`. A raised road or path → `other` |
| `well` vs `recharge` | A well alone → `well`. A well with a filter chamber, pipe or channel leading runoff **into** it → `recharge` |
| Any two labels, still unsure | `unclear`. Write the two candidates in notes, e.g. "storage or catchment" |

### 3.4 Other situations

| Case | Decision |
|---|---|
| Only a signboard, no structure visible | `unclear` |
| Signboard plus a visible structure | label the structure; don't use the board's text; write "board" in notes |
| Two structures in one photo | label the main one (the largest, or the one in the centre); note the other |
| Under construction | label what it will clearly be; `unclear` if it's too early to tell |
| Dry structure | label it as if it held water; write "dry" in notes |

## 4. Positives and inclusion rule (unchanged from the first audit)

- `storage` and `recharge` are positive; `well`, `catchment` and `other` are not; `unclear` is
  left out of the denominator.
- A category segment enters the positive set if at least **50 %** of its non-`unclear` photos
  are positive **and** the lower bound of the 95 % Wilson interval is at least **30 %**.
- IF/IAY is never positive.

## 5. Procedure

1. The coordinator sends `labeller_A.zip` to labeller A and `labeller_B.zip` to labeller B.
   Neither zip contains the key. The coordinator keeps `coordinator/` and does not label.
2. Each labeller opens `view.html`, labels every ID in their own `labels_<X>.csv` (one label,
   lower case, as in §3), and saves it as CSV without reordering rows. Labellers don't discuss
   photos or compare sheets until both sheets are handed in, and don't change a sheet after
   handing it in.
3. The returned sheets are checked for format only (240 IDs, allowed labels). A sheet with a
   format problem goes back to its labeller to fix; the problem is logged under Deviations.
   Nobody else edits a labeller's sheet.
4. Agreement is computed on the **raw** sheets: raw agreement and Cohen's kappa (6 labels, and
   harvesting structure or not). It is reported as it comes out. A low kappa is a limitation,
   not a reason to relabel.
5. Resolution, as in the first audit: where both agree, that label; both `unclear`, excluded;
   any other disagreement makes the photo **not positive** (strict rule, primary). Lenient rule
   (positive if either labeller said positive) is reported as a sensitivity check.
6. Only after both sheets are final is the key used, to compute per-segment shares, apply §4,
   build the presence set and rerun the validation.

## 6. Sign-off

[ name ], 2026-12-08

---

## Deviations (add only after labelling has started)

| Date | Change | Reason |
|---|---|---|
| 2026-12-10 | Labeller A is also the coordinator who holds `key.csv` (§5.1 says the coordinator does not label). Labeller A labels from a copy of the pack outside the project folder and does not open `coordinator/` until both sheets are handed in. Labeller B is independent and never had access to the key. | Decided by the coordinator when pack B was sent out. |
