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


fa, rd = {}, {}
for p in raw("ventures"):
    for reg in {r["Name"] for r in p["RegionList"]}:
        n, total = fa.get(reg, (0, 0.0))
        fa[reg] = (n + 1, total + p["HouseMoney"])
for r in raw("loans"):
    if r["Region"] is None:
        continue
    n, total = rd.get(r["Region"], (0, 0.0))
    rd[r["Region"]] = (n + 1, total + (r["AmountLent"] or 0.0))
expected = sorted(((reg, n, total, *rd[reg]) for reg, (n, total) in fa.items() if reg in rd), key=lambda x: -x[2])
compare(expected, ordered=True)
