"""
rebuild_pull_log.py
───────────────────
Re-creates data/raw/mgnrega/pull_log.json, which tools/pull_mgnrega.py wrote on
2026-10-04 and which was lost with the laptop (data/raw/mgnrega/*.json is
git-ignored). tools/validate_mgnrega.py reads it only for its "Provenance"
lines.

Source: the tracked data/raw/mgnrega/PROVENANCE.md, which pull_mgnrega.py wrote
from the same log in the same run. It holds, per request: label, file, timestamp,
HTTP status, bytes, rows and the full form data.

RECONSTRUCTED, not original:
  * "attempt" is set to 1 for every request. The pull report of 2026-10-04 said all
    requests returned HTTP 200 first time with no retries.
  * "curl" is rebuilt with the same formula as pull_mgnrega.curl_for().
  * Every entry carries "reconstructed": true and the file carries no other change.

Usage (repo root):  python -P tools/rebuild_pull_log.py [--force]
"""

import argparse
import json
import os
import re
import shlex
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "mgnrega")
ENDPOINT = ("https://bhuvan-app2.nrsc.gov.in/bhugram/bhugram_dashboard/php/reports/"
            "accepted_geotags.php")


def curl_for(data: dict) -> str:          # same formula as tools/pull_mgnrega.py
    return ("curl -sS -X POST " + ENDPOINT +
            " -H 'Content-Type: application/x-www-form-urlencoded'" +
            " --data " + shlex.quote(urllib.parse.urlencode(data)))


def parse(md: str) -> list:
    rows = {}
    for m in re.finditer(r"^\| (\d+) \| (.+?) \| `(.+?)` \| (\S+) \| (\d+) \| (\d+) \| (\d+) \|$",
                         md, re.M):
        i, label, file, ts, status, nbytes, nrows = m.groups()
        rows[int(i)] = dict(label=label, file=file, timestamp=ts, status=int(status),
                            bytes=int(nbytes), rows=int(nrows))
    forms = {}
    for m in re.finditer(r"^### (\d+)\. .+?\n\n```\n(.*?)\n```", md, re.M | re.S):
        kv = [ln.split("=", 1) for ln in m.group(2).splitlines() if "=" in ln]
        forms[int(m.group(1))] = {k: v for k, v in kv}
    if not rows or set(rows) != set(forms):
        raise SystemExit(f"PROVENANCE.md parse mismatch: {len(rows)} table rows, {len(forms)} form blocks")
    log = []
    for i in sorted(rows):
        r = rows[i]
        log.append({"label": r["label"], "form": forms[i], "file": r["file"],
                    "curl": curl_for(forms[i]), "timestamp": r["timestamp"],
                    "status": r["status"], "attempt": 1, "bytes": r["bytes"],
                    "rows": r["rows"], "reconstructed": True})
    return log


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    out = os.path.join(RAW, "pull_log.json")
    if os.path.exists(out) and not a.force:
        sys.exit(f"{out} exists; use --force to replace it")
    md = open(os.path.join(RAW, "PROVENANCE.md"), encoding="utf-8").read()
    log = parse(md)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(log, fh, indent=1)
    s0 = sum(e["rows"] for e in log if e["form"].get("stage") == "0" and "CHECK" not in e["label"])
    s3 = sum(e["rows"] for e in log if e["form"].get("stage") == "3" and "CHECK" not in e["label"])
    print(f"wrote {out}: {len(log)} requests; rows stage 0 = {s0:,}, stage 3 = {s3:,} "
          f"(expected 38,815 and 43,474)")
