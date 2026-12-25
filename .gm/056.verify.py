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


way = {m["MechanismID"]: m for m in raw("mechanisms")}
back = {}
for r in raw("repayments"):
    back[r["DealID"]] = back.get(r["DealID"], 0) + r["Quantity"]
rows = {}
for d in raw("deals"):
    m = way[d["MechanismID"]]
    if m["Kind"] != "Lending" or not d["DueOn"] or d["DueOn"][:10] > "1986-12-31":
        continue
    r = rows.setdefault(m["Name"], [0, 0.0, 0.0])
    r[0] += 1
    r[1] += d["Amount"] * (1 + (m["Rate"] or 0) / 100 * m["Years"])
    r[2] += back.get(d["DealID"], 0) * (m["WorthEach"] or 0)
expected = [(n, k, round(o / 1e6, 1), round(b / 1e6, 1), round(100 * b / o, 1)) for n, (k, o, b) in rows.items()]
compare(sorted(expected, key=lambda r: (-r[4], r[0])), ordered=True)
