# Photo labelling protocol: re-audit (December 2026)

> Fixed on **2026-12-08, before anyone has seen a re-audit photo.** Sections 1–7 are not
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

## 3. Labels (unchanged from the first audit)

Allowed labels: `storage`, `recharge`, `well`, `catchment`, `other`, `unclear`.

| Label | Definition |
|---|---|
| storage | A structure built to hold surface water: an open water body, or an embankment, wall or dam that impounds water. Dry is fine if the structure is clearly there |
| recharge | A structure built mainly to put water into the ground, without a visible open body of water |
| well | A structure for taking water out of the ground |
| catchment | Treatment of land or slopes to slow runoff and hold soil, with no storage or recharge structure in view |
| other | Clearly not a water work (house, road, building, cattle shed, toilet, plantation, any non-water asset) |
| unclear | Can't be decided from the photo |

## 4. Edge cases (unchanged)

| Case | Decision |
|---|---|
| Percolation tank | storage |
| Check dam with no water, wall visible | storage |
| Check dam with no water, wall not clear | unclear |
| Gully plug / loose-boulder structure | catchment |
| Only a signboard, no structure visible | unclear |
| Signboard plus a visible structure | label the structure, write "board" in notes; don't use the board's text |
| Two structures in one photo | label the main one, note the other |
| Structure under construction | unclear if too early to tell; otherwise label what it is |

## 5. Positives and inclusion rule (unchanged)

- `storage` and `recharge` are positive; `well`, `catchment` and `other` are not; `unclear` is
  left out of the denominator.
- A category segment enters the positive set if at least **50 %** of its non-`unclear` photos
  are positive **and** the lower bound of the 95 % Wilson interval is at least **30 %**.
- IF/IAY is never positive.

## 6. Procedure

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
6. Only after both sheets are final is the key used, to compute per-segment shares, apply §5,
   build the presence set and rerun the validation.

## 7. Sign-off

[ name ], 2026-12-08

---

## Deviations (add only after labelling has started)

| Date | Change | Reason |
|---|---|---|
