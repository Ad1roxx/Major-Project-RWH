"""
tools/build_reaudit.py
──────────────────────
Build a fresh blinded photo-labelling set (re-audit) from the MGNREGA geotags.

    python -P tools/build_reaudit.py [--seed 20261208] [--out reports/photo_audit/reaudit]

Design (same as the first audit, docs/PHOTO_LABELLING_GUIDE.md):
  30 records from each category segment WC, WH, RS, DP, IF, LD, FP, plus 30 from
  IF/IAY as a check; each group split across stages 0 and 3 in proportion to the
  pool (largest remainder). Records come from data/interim/mgnrega_all.parquet
  (observer names already dropped). The draw uses --seed. A record whose photo
  cannot be downloaded is replaced by the next record of the same group and
  stage in the seeded order, and the replacement is listed in the report.

Photos are re-encoded (longest side 1600 px, JPEG quality 90), which drops
EXIF metadata such as GPS position and time, so a photo can't be traced back
to its record. IDs R001..R240 are assigned in a seeded random order.

Writes (all git-ignored under reports/photo_audit/):
  <out>/coordinator/key.csv          random_id -> record (coordinator only)
  <out>/coordinator/sample.csv       the draw, with replacements
  <out>/coordinator/README.md        what was built and how
  <out>/RWH_photo_labelling_<X>/   1_READ_ME_FIRST.txt, 2_viewer.html, 3_label_guide.txt,
                                    labels_<X>.csv, photos/ (no key)
  <out>/RWH_photo_labelling_<X>.zip   the same folders, zipped for sending
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
import shutil
import sys
import time
import zipfile

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]
ROOT = os.path.dirname(_HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import requests  # noqa: E402
from PIL import Image  # noqa: E402

PARQUET = os.path.join(ROOT, "data", "interim", "mgnrega_all.parquet")
SEGS = ["WC", "WH", "RS", "DP", "IF", "LD", "FP"]
N = 30
LABELS = ["storage", "recharge", "well", "catchment", "other", "unclear"]


def quotas(pool: pd.DataFrame, n: int) -> dict:
    share = pool["stage"].value_counts() / len(pool)
    raw = share * n
    k = np.floor(raw).astype(int)
    for s in (raw - k).sort_values(ascending=False).index[: n - k.sum()]:
        k[s] += 1
    return {s: int(v) for s, v in k.items() if v > 0}


def fetch(url: str) -> bytes | None:
    try:
        r = requests.get(url, timeout=60)
        if r.status_code == 200 and r.content:
            img = Image.open(io.BytesIO(r.content)).convert("RGB")
            img.thumbnail((1600, 1600))
            buf = io.BytesIO()
            img.save(buf, "JPEG", quality=90)   # new file: no EXIF carried over
            return buf.getvalue()
    except Exception:
        pass
    return None


VIEW = """<!doctype html><html><head><meta charset="utf-8"><title>Photo labelling</title>
<style>body{background:#111;color:#eee;font-family:sans-serif;margin:0;display:flex}
#main{flex:1;text-align:center}#id{font-size:42px;font-weight:bold;margin:12px}
#img{max-width:100%;max-height:80vh}.nav{margin:10px;font-size:18px}
button{font-size:18px;padding:6px 18px;margin:0 8px}
#guide{width:430px;background:#1d1d1d;padding:12px 16px;font-size:13.5px;line-height:1.35;
overflow-y:auto;height:100vh;box-sizing:border-box;border-left:1px solid #333}
#guide h3{margin:10px 0 4px;color:#9cf}#guide b{color:#fd6}#guide li{margin-bottom:4px}
.hide{display:none}</style></head>
<body><div id="main"><div id="id"></div><img id="img"><div class="nav">
<button onclick="go(-1)">&larr; previous</button><span id="pos"></span>
<button onclick="go(1)">next &rarr;</button></div>
<div style="color:#999">Arrow keys move. G shows or hides the labelling guide. Type the label for the ID shown above into your sheet.</div></div>
<div id="guide"><h3>Decision order: stop at the first yes</h3><ol>
<li>Can't see the work (blurred, dark, only people, only a signboard, close-up with no context)? <b>unclear</b></li>
<li>Open water held back, or a basin / a wall or bank across a stream built to hold it (even dry)? <b>storage</b></li>
<li>Pit, shaft or stone-filled trench sending rainwater into the ground, or a filter/pipe feeding runoff into a well? <b>recharge</b></li>
<li>A well or borewell for drawing water up? <b>well</b></li>
<li>Land shaped to slow runoff or hold soil, spread along a field, slope or gully (bunds, contour trenches, stone lines, gully plugs, levelling)? <b>catchment</b></li>
<li>Anything else identifiable: <b>other</b></li></ol>
<h3>Hard pairs</h3><ul>
<li><b>Check dam vs gully plug:</b> built wall spanning a stream, about knee height or more = storage; low heap of loose stones/sandbags across a small gully = catchment</li>
<li><b>Farm pond vs trench:</b> basin several metres long AND wide = storage; long narrow cut under ~1 m wide, in rows on a slope = catchment</li>
<li><b>Percolation tank vs recharge pit:</b> open basin = storage; small stone/gravel-filled pit or shaft = recharge</li>
<li><b>Recharge pit vs soak pit:</b> by a field, stream, drain or well = recharge; by a house, bathroom, handpump or toilet = other</li>
<li><b>Plantation:</b> on visible bunds/trenches = catchment; along a road or in a block, no earthwork = other</li>
<li><b>Bund vs road:</b> low ridge along a field edge or contour = catchment; raised road or path = other</li>
<li><b>Well vs recharge:</b> well alone = well; well with a filter/pipe/channel leading runoff in = recharge</li>
<li>Still torn between two? <b>unclear</b>, and write both in notes</li></ul>
<h3>Other situations</h3><ul>
<li>Signboard + structure: label the structure, ignore the board's text, note "board"</li>
<li>Two structures: label the main one, note the other</li>
<li>Dry: label as if it held water, note "dry"</li>
<li>Under construction: label what it clearly will be; unclear if too early</li></ul></div>
<script>const order=__ORDER__;let i=0;function show(){const id=order[i];
document.getElementById('id').textContent=id;document.getElementById('img').src='photos/'+id+'.jpg';
document.getElementById('pos').textContent=(i+1)+' / '+order.length;}
function go(d){i=(i+d+order.length)%order.length;show();}
document.addEventListener('keydown',e=>{if(e.key=='ArrowRight')go(1);if(e.key=='ArrowLeft')go(-1);
if(e.key=='g'||e.key=='G')document.getElementById('guide').classList.toggle('hide');});show();</script>
</body></html>"""


README = """PHOTO LABELLING - labeller __X__  (about 30 minutes)
==================================================

WHAT TO DO
1. Open 2_viewer.html (double-click; it opens in your browser, no internet needed).
   It shows one photo at a time with its ID (e.g. R017) in big letters.
   Arrow keys = next / previous.  G = show / hide the labelling rules on the right.
2. Open labels___X__.csv in Excel. One row per photo ID: random_id, label, notes.
3. For each photo, find its ID in the sheet and type ONE word in the "label" column:
       storage   recharge   well   catchment   other   unclear
4. "notes" is optional: dry, board, blurred, or e.g. "storage or catchment" if torn.
5. The viewer order is shuffled on purpose: always match by the ID, not the row.
   Do all 240 (the counter under the photo shows how far you are).
6. Save as CSV (Excel: File > Save As > "CSV UTF-8"). Don't sort or reorder rows.
7. Send back ONLY labels___X__.csv.
8. Work alone. Don't discuss photos with the other labeller until both sheets are in.

THE LABELS IN ONE LINE EACH (go down the list, stop at the first that fits)
  unclear    you can't see the work (blurred, dark, only people or a signboard)
  storage    holds water: pond, tank, farm pond, check dam wall across a stream (even dry)
  recharge   pit, shaft or stone-filled trench sending rainwater into the ground
  well       a well or borewell for drawing water up
  catchment  land shaped on fields/slopes: bunds, contour trenches, gully plugs, levelling
  other      not a water work: house, road, shed, toilet, canal, plantation on its own

Label what the photo SHOWS. If you'd be guessing, use "unclear".
Not sure between two labels? Press G in the viewer, or open 3_label_guide.txt.
"""


INSTRUCTIONS = """PHOTO LABELLING - labeller __X__
================================

HOW TO WORK
1. Open view.html in any browser (works offline). It shows one photo at a time with its
   ID (R001-R240) in large type. Arrow keys move; G shows or hides the labelling guide.
2. Open labels___X__.csv in Excel, LibreOffice or a text editor. For each ID, type ONE label
   in the "label" column, in lower case, exactly as written:
       storage   recharge   well   catchment   other   unclear
3. Label what the photo SHOWS, not what the work was meant to be. Don't guess: if you
   can't tell, use "unclear".
4. Use "notes" for short remarks: dry, board, blurred, two structures, under construction,
   or the two labels you were torn between (e.g. "storage or catchment").
5. The viewer order differs from the sheet order on purpose: always check the ID above the
   photo. Label every row.
6. Save as CSV (in Excel: "CSV UTF-8"). Don't sort or reorder rows, don't add columns.
7. Work alone. Don't discuss photos or compare sheets with the other labeller until both
   sheets are handed in. Don't change your sheet after handing it in.
Time: a few seconds per photo, about 20-30 minutes in all.


DECISION ORDER - go down the list and stop at the FIRST "yes"
1. Can you NOT see the work itself? (blurred, dark, only people, only a signboard, a
   close-up with no surroundings)                                         -> unclear
2. Is there open water held back, or a structure built to hold it: a basin, or a wall
   or bank across a stream? (dry is fine if the basin or wall is clear)  -> storage
3. Is there a pit, shaft or trench meant to send rainwater INTO the ground, with no
   basin holding open water, or a filter/pipe feeding runoff into a well? -> recharge
4. Is it a structure for drawing water UP from the ground?               -> well
5. Is the land itself shaped to slow runoff or hold soil, spread along a field, slope
   or gully? (bunds, trenches, stone lines, gully plugs, levelling)       -> catchment
6. Anything else you can identify                                         -> other


DEFINITIONS

storage - holds surface water in place
  Look for: pond, tank or lake; FARM POND (dug basin, roughly square or rectangular,
  several metres each way, often with a raised earth rim); CHECK DAM / STOP DAM /
  BANDHARA (masonry, concrete or earthen wall across a stream channel, usually knee
  height or more, spanning the channel); percolation tank; desilted tank or pond.
  NOT: a narrow trench (catchment); loose stones across a gully (catchment);
  a canal or channel carrying water along (other).

recharge - sends rainwater into the ground, without holding an open pool
  Look for: RECHARGE PIT or SHAFT (small square or round pit, often lined or filled with
  boulders, gravel or sand); recharge trench FILLED WITH STONES; filter chamber or pipe
  feeding runoff into a well or borewell; percolation pit beside a field.
  NOT: household soak pit for bathroom/handpump wastewater next to a house (other);
  an open pond (storage); an empty contour trench on a slope (catchment).

well - takes groundwater out
  Look for: dug or open well (round or square shaft, often lined, with a parapet wall);
  ring well; borewell or tubewell with a handpump, motor or concrete platform.
  NOT: a well with a recharge filter/pipe feeding into it (recharge); an overhead
  water tank (other).

catchment - treatment of land or slopes, spread over an area, that slows runoff and holds soil
  Look for: FIELD or CONTOUR BUNDS (low earth or stone ridges along a field or across a
  slope); CONTOUR TRENCHES, continuous or staggered (long narrow cuts, under about 1 m
  wide, in rows along a slope); GULLY PLUGS / LOOSE-BOULDER STRUCTURES (small heaps of
  loose stones or sandbags across a small gully, below knee height); stone bunds; land
  levelling or terracing; plantation ON visible bunds or trenches.
  NOT: a dam wall spanning a stream channel (storage); a stone-filled pit (recharge);
  plantation with no bunds or trenches visible (other); a road embankment (other).

other - clearly not a water-harvesting, recharge or water-drawing work
  House (e.g. IAY housing), cattle or goat shed, toilet, soak pit for household
  wastewater, vermicompost or NADEP pit, road, culvert, building, roadside or block
  plantation, irrigation canal or field channel, overhead tank, any non-water asset.

unclear - the photo can't tell you which label applies
  Blurred or dark; only people; only a signboard; a close-up of soil, stones or water with
  no context; too early in construction to tell; you'd be guessing between two labels.
  NOT: a photo that clearly shows one of the works above, even if small or dry.


TIE-BREAKERS FOR THE HARD PAIRS
  Check dam vs gully plug   built wall spanning a stream, ~knee height or more = storage;
                            low heap of LOOSE stones/sandbags across a small gully = catchment
  Farm pond vs trench       basin several metres long AND wide = storage;
                            long narrow cut under ~1 m wide, in rows on a slope = catchment
  Percolation tank vs pit   open basin = storage; small stone/gravel-filled pit = recharge
  Recharge pit vs soak pit  beside a field, stream, drain or well = recharge;
                            beside a house, bathroom, handpump or toilet = other
  Plantation                on visible bunds/trenches = catchment; otherwise = other
  Bund vs road              low ridge along a field edge or contour = catchment;
                            raised road or path = other
  Well vs recharge          well alone = well; well with filter/pipe/channel leading in = recharge
  Still unsure              unclear, and write both candidates in notes


OTHER SITUATIONS
  Signboard only                    unclear
  Signboard plus a structure        label the structure; don't use the board's text; note "board"
  Two structures in one photo       label the main one (largest or central); note the other
  Under construction                label what it will clearly be; unclear if too early
  Dry structure                     label as if it held water; note "dry"
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261208)
    ap.add_argument("--out", default=os.path.join(ROOT, "reports", "photo_audit", "reaudit"))
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between downloads")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    coord = os.path.join(out, "coordinator")
    cache = os.path.join(coord, "photos_by_record")
    os.makedirs(cache, exist_ok=True)

    df = pd.read_parquet(PARQUET, columns=["collection_sno", "workcode", "category_seg", "third_seg",
                                            "stage", "path1"])
    is_iay = df["third_seg"].fillna("") == "IAY"
    groups = [(s, df[(df.category_seg == s) & ~is_iay]) for s in SEGS]
    groups.append(("IF_IAY", df[(df.category_seg == "IF") & is_iay]))

    rng = np.random.default_rng(a.seed)
    rows, replaced = [], []
    for g, pool in groups:
        for stage, k in quotas(pool, N).items():
            cand = pool[pool.stage == stage]
            cand = cand.iloc[rng.permutation(len(cand))]
            got = 0
            for r in cand.itertuples():
                if got == k:
                    break
                f = os.path.join(cache, f"{r.collection_sno}.jpg")
                if not os.path.exists(f):
                    data = fetch(r.path1)
                    time.sleep(a.delay)
                    if data is None:
                        replaced.append((g, stage, r.collection_sno))
                        continue
                    with open(f, "wb") as fh:
                        fh.write(data)
                rows.append({"collection_sno": r.collection_sno, "group": g, "category_seg": r.category_seg,
                             "stage": stage, "workcode": r.workcode, "photo_url": r.path1})
                got += 1
            print(f"{g:7s} stage {stage}: {got}/{k} photos", flush=True)

    smp = pd.DataFrame(rows)
    ids = [f"R{i:03d}" for i in range(1, len(smp) + 1)]
    smp = smp.iloc[rng.permutation(len(smp))].reset_index(drop=True)
    smp.insert(0, "random_id", ids)
    smp.to_csv(os.path.join(coord, "key.csv"), index=False)
    pd.DataFrame(replaced, columns=["group", "stage", "collection_sno_failed"]).to_csv(
        os.path.join(coord, "download_failures_replaced.csv"), index=False)

    view_order = list(np.array(ids)[rng.permutation(len(ids))])
    for who in ("A", "B"):
        d = os.path.join(out, f"RWH_photo_labelling_{who}")
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(os.path.join(d, "photos"))
        for r in smp.itertuples():
            shutil.copy2(os.path.join(cache, f"{r.collection_sno}.jpg"), os.path.join(d, "photos", f"{r.random_id}.jpg"))
        with open(os.path.join(d, "2_viewer.html"), "w", encoding="utf-8") as fh:
            fh.write(VIEW.replace("__ORDER__", json.dumps(view_order)))
        with open(os.path.join(d, "1_READ_ME_FIRST.txt"), "w", encoding="utf-8") as fh:
            fh.write(README.replace("__X__", who))
        guide = INSTRUCTIONS[INSTRUCTIONS.index("DECISION ORDER"):]
        with open(os.path.join(d, "3_label_guide.txt"), "w", encoding="utf-8") as fh:
            fh.write("LABEL GUIDE - only needed when you're unsure\n"
                     "============================================\n\n" + guide)
        pd.DataFrame({"random_id": ids, "label": "", "notes": ""}).to_csv(
            os.path.join(d, f"labels_{who}.csv"), index=False)
        zp = os.path.join(out, f"RWH_photo_labelling_{who}.zip")
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_STORED) as z:
            for base, _, files in os.walk(d):
                for f in files:
                    p = os.path.join(base, f)
                    z.write(p, os.path.relpath(p, out))

    counts = smp.groupby(["group", "stage"]).size().unstack(fill_value=0)
    with open(os.path.join(coord, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# Re-audit set, built {dt.date.today().isoformat()}\n\n"
                 f"Seed {a.seed}; {len(smp)} photos; source `data/interim/mgnrega_all.parquet`.\n"
                 f"Download failures replaced: {len(replaced)} (see download_failures_replaced.csv).\n\n"
                 "Records per group and stage:\n\n```\n" + counts.to_string() + "\n```\n\n"
                 "Send `RWH_photo_labelling_A.zip` and `RWH_photo_labelling_B.zip`. **Never send this coordinator folder.**\n")
    print(counts.to_string())
    print(f"\n{len(smp)} photos; {len(replaced)} download failures replaced\nwritten to {out}")


if __name__ == "__main__":
    main()
