import json
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build_db import DB, RAW  # noqa: E402  (BASEMENT_DB and BASEMENT_RAW move them, for tests)
NNN = Path(__file__).name.split(".")[0]


def raw(name):
    return json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)) <= 0.01
    return a == b


def compare(expected, ordered):
    text = (ROOT / ".gm" / f"{NNN}.sql").read_text(encoding="utf-8")
    con = duckdb.connect(str(DB), read_only=True)
    got = [tuple(r) for r in con.execute(text).fetchall()]
    if not ordered:
        got, expected = sorted(got, key=lambda r: str(r[0])), sorted(expected, key=lambda r: str(r[0]))
    ok = len(got) == len(expected) and all(
        len(g) == len(e) and all(same(x, y) for x, y in zip(g, e)) for g, e in zip(got, expected)
    )
    print(f"match: {ok}")


g = {}
for p in raw("ventures"):
    x = g.setdefault(p["Meeting"], [0, 0, 0.0, p["MeetingDate"]])
    x[0] += 1
    x[1] += p["Ownership"] == "Private"
    x[2] += p["HouseMoney"]
    x[3] = min(x[3], p["MeetingDate"])
keep = sorted((v[3], bm, v) for bm, v in g.items() if v[1] >= 3)
expected = [(bm, v[0], v[1], v[2]) for _, bm, v in keep]
compare(expected, ordered=True)
