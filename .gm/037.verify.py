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



last = {}
for r in raw("results"):
    k = (r["Measure"], r["VentureID"])
    if r["Reached"] is not None and (k not in last or r["Year"] > last[k]["Year"]):
        last[k] = r
expected = []
for m in sorted({k[0] for k in last}):
    mine = [r for k, r in last.items() if k[0] == m]
    got, aim = sum(r["Reached"] for r in mine), sum(r["Target"] for r in mine)
    expected.append((m, len(mine), got, aim, round(100 * got / aim, 1)))
compare(expected, ordered=True)
