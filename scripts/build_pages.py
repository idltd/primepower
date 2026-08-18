"""Build compact static data used by the GitHub Pages explorer."""

from __future__ import annotations

import csv
import gzip
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUTPUT = ROOT / "web" / "data"


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    counting = json.loads((RESULTS / "counting" / "summary.json").read_text(encoding="utf-8"))
    carries = json.loads((RESULTS / "carries" / "summary.json").read_text(encoding="utf-8"))
    million = json.loads((RESULTS / "million" / "summary.json").read_text(encoding="utf-8"))
    limit = million["range"][1]
    bundle = {"counting": counting, "carries": carries, "million": million, "limit": limit}
    (OUTPUT / "summary.json").write_text(json.dumps(bundle, separators=(",", ":")), encoding="utf-8")

    data = bytearray(limit * 4)
    height, nodes, support = 0, 1, 0
    with gzip.open(RESULTS / "counting" / "successor_transitions.csv.gz", "rt", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            n = int(row["n"])
            offset = (n - 1) * 4
            data[offset:offset + 4] = bytes((int(row["source_shape_id"]), height, nodes, support))
            height += int(row["height_delta"])
            nodes += int(row["node_delta"])
            support += int(row["support_delta"])
            target_shape = int(row["target_shape_id"])
    data[-4:] = bytes((target_shape, height, nodes, support))
    (OUTPUT / "timeline.bin").write_bytes(data)
    (ROOT / "web" / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Wrote {len(data):,} timeline bytes and static summary data")


if __name__ == "__main__":
    main()
