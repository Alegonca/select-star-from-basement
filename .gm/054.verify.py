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


ways = {}
for d in raw("deals"):
    ways.setdefault(d["VentureID"], set()).add(d["MechanismID"])
rows = {}
for v in raw("ventures"):
    r = rows.setdefault(v["Trade"], [0, 0, 0])
    r[0] += 1
    if len(ways.get(v["VentureID"], ())) > 1:
        r[1], r[2] = r[1] + 1, r[2] + (v["HouseMoney"] or 0)
compare([(t, *r) for t, r in sorted(rows.items())], ordered=True)
