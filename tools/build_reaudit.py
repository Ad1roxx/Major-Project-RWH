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
  <out>/labeller_A/, labeller_B/     photos/, view.html, labels_<X>.csv (no key)
  <out>/labeller_A.zip, labeller_B.zip   the same folders, zipped for sending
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
<style>body{background:#111;color:#eee;font-family:sans-serif;margin:0;text-align:center}
#id{font-size:42px;font-weight:bold;margin:12px}#img{max-width:96vw;max-height:80vh}
.nav{margin:10px;font-size:18px}button{font-size:18px;padding:6px 18px;margin:0 8px}</style></head>
<body><div id="id"></div><img id="img"><div class="nav"><button onclick="go(-1)">&larr; previous</button>
<span id="pos"></span><button onclick="go(1)">next &rarr;</button></div>
<div style="color:#999">Arrow keys also work. Type the label for the ID shown above into your sheet.</div>
<script>const order=__ORDER__;let i=0;function show(){const id=order[i];
document.getElementById('id').textContent=id;document.getElementById('img').src='photos/'+id+'.jpg';
document.getElementById('pos').textContent=(i+1)+' / '+order.length;}
function go(d){i=(i+d+order.length)%order.length;show();}
document.addEventListener('keydown',e=>{if(e.key=='ArrowRight')go(1);if(e.key=='ArrowLeft')go(-1);});show();</script>
</body></html>"""


INSTRUCTIONS = """PHOTO LABELLING - labeller __X__
================================

1. Open view.html in any browser (works offline). It shows one photo at a time with
   its ID (R001-R240) in large type. Use the buttons or the arrow keys.
2. Open labels___X__.csv in Excel, LibreOffice or a text editor. For each ID, type ONE
   label in the "label" column, in lower case, exactly as written:

     storage    a structure built to hold surface water: open water, or an embankment,
                wall or dam that impounds water (dry is fine if the structure is clear)
     recharge   a structure built mainly to put water into the ground, no open water
     well       a structure for taking water out of the ground
     catchment  treatment of land or slopes (bunds, trenches, gully plugs, levelling),
                no storage or recharge structure in view
     other      clearly not a water work (house, road, building, shed, toilet, plantation)
     unclear    can't be decided from the photo

   Edge cases: percolation tank = storage. Dry check dam with the wall visible = storage;
   wall not clear = unclear. Gully plug / loose-boulder structure = catchment. Only a
   signboard = unclear. Signboard plus a structure: label the structure, don't use the
   board's text, write "board" in notes. Two structures: label the main one, note the
   other. Under construction: unclear if too early to tell.

3. Label what the photo SHOWS, not what the work was meant to be. If you can't tell,
   use "unclear" - don't guess.
4. Use "notes" for short remarks: dry, board, blurred, two structures, under construction.
5. The viewer order differs from the sheet order on purpose: always check the ID above
   the photo. Label every row.
6. Save as CSV (in Excel: "CSV UTF-8"). Don't sort or reorder rows, don't add columns.
7. Work alone. Don't discuss photos or compare sheets with the other labeller until both
   sheets are handed in. Don't change your sheet after handing it in.

Time: a few seconds per photo, about 20-30 minutes in all.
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
        d = os.path.join(out, f"labeller_{who}")
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(os.path.join(d, "photos"))
        for r in smp.itertuples():
            shutil.copy2(os.path.join(cache, f"{r.collection_sno}.jpg"), os.path.join(d, "photos", f"{r.random_id}.jpg"))
        with open(os.path.join(d, "view.html"), "w", encoding="utf-8") as fh:
            fh.write(VIEW.replace("__ORDER__", json.dumps(view_order)))
        pd.DataFrame({"random_id": ids, "label": "", "notes": ""}).to_csv(
            os.path.join(d, f"labels_{who}.csv"), index=False)
        with open(os.path.join(d, "INSTRUCTIONS.txt"), "w", encoding="utf-8") as fh:
            fh.write(INSTRUCTIONS.replace("__X__", who))
        zp = os.path.join(out, f"labeller_{who}.zip")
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
                 "Send `labeller_A.zip` and `labeller_B.zip`. **Never send this coordinator folder.**\n")
    print(counts.to_string())
    print(f"\n{len(smp)} photos; {len(replaced)} download failures replaced\nwritten to {out}")


if __name__ == "__main__":
    main()
