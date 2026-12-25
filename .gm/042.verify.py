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


year = {m["Meeting"]: int(m["HeldOn"][:4]) for m in raw("meetings")}
where = {p["VentureID"]: p["Meeting"] for p in raw("ventures")}
rows = {y: [y, 0, 0, 0, 0] for y in sorted(set(year.values()))}
for m in raw("meetings"):
    rows[year[m["Meeting"]]][1] += 1
    rows[year[m["Meeting"]]][2] += m["CupsServed"]
for label in where.values():
    rows[year[label]][3] += 1
for b in raw("votes"):
    rows[year[where[b["VentureID"]]]][4] += b["Vote"] == "Against"
compare([tuple(r) for r in rows.values()], ordered=True)
