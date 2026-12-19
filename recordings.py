"""Verify public SLOW5 fixtures and compare projections on the acquisition clock."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np

from benchmark import block_limit
from orchestra import center, measure, reads

MANIFEST = Path(__file__).parent / "examples" / "sources.json"


def verified(root, commit, item, download):
    path = root / item["path"]
    if not path.exists() and download:
        url = f"https://raw.githubusercontent.com/hasindu2008/slow5tools/{commit}/{item['path']}"
        with urlopen(url, timeout=60) as response:
            data = response.read()
    else:
        data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise ValueError(f"checksum mismatch for {path}")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return data.decode("utf8")


def describe(name, rate, x):
    if rate != 4000 or len(x) < rate + 20:
        raise ValueError("analysis requires 4 kHz and a 1 s window with margins")
    start = (len(x) - rate) // 2
    clip = x[start:start + rate]
    row = measure(name, rate, x)
    row["middle_start"] = start
    row["middle_above_500hz"] = measure(name, rate, clip)["fraction_above_500hz"]
    # Change block origin by up to nine samples without circular wraparound.
    scores = [block_limit(center(x[start+i:start+i+rate]), 10) for i in range(10)]
    row["middle_r400"] = round(scores[0], 6)
    row["middle_r800"] = round(block_limit(center(clip), 5), 6)
    row["origin_span"] = round(max(scores) - min(scores), 6)
    # Nested 50 ms and 2.5 ms partitions. Remove local means before projection.
    local = clip.reshape(-1, 200)
    residual = (local - local.mean(axis=1, keepdims=True)).ravel()
    row["local_r400"] = round(block_limit(residual, 10), 6)
    row["slow_share"] = round(block_limit(center(clip), 200), 6)
    return row


def audit(root, download=False):
    manifest = json.loads(MANIFEST.read_text())
    rows, ids, traces = [], set(), set()
    for item in manifest["files"]:
        data = verified(root, manifest["commit"], item, download)
        for name, rate, x in reads(io.StringIO(data)):
            digest = hashlib.sha256(x.astype("<f8").tobytes()).digest()
            if name in ids or digest in traces:
                raise ValueError("duplicate read ID or calibrated trace")
            ids.add(name)
            traces.add(digest)
            rows.append(dict(source=item["path"], **describe(name, rate, x)))
    if len(rows) != 10:
        raise ValueError("expected ten distinct recordings")
    fields = ("fraction_above_500hz", "middle_above_500hz", "middle_r400",
              "middle_r800", "origin_span", "local_r400", "slow_share")
    summary = {key: [round(float(v), 7) for v in
                     np.percentile([r[key] for r in rows], [0, 50, 100])]
               for key in fields}
    return dict(commit=manifest["commit"], samples=sum(r["samples"] for r in rows),
                min_median_max=summary, reads=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--download", action="store_true", help="fetch missing pinned files")
    args = parser.parse_args()
    print(json.dumps(audit(args.cache, args.download), indent=2, allow_nan=False))
