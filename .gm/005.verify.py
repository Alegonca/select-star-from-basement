"""Recompute case 005 in plain Python from records/ and compare with .gm/005.sql.

    uv run python .gm/005.verify.py

Prints only whether the two agree.
"""
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build_db import DB, RAW  # noqa: E402  (BASEMENT_DB and BASEMENT_RAW move them, for tests)


def raw(name):
    return json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))


def sql_rows():
    con = duckdb.connect(str(DB), read_only=True)
    return con.execute((ROOT / ".gm" / "005.sql").read_text(encoding="utf-8")).fetchall()


def close(a, b, tol):
    if isinstance(a, str) or isinstance(b, str) or a is None or b is None:
        return a == b
    return abs(float(a) - float(b)) <= tol


def match(expected, got, tols):
    """expected holds unrounded values; tols gives the allowed gap per column."""
    return len(expected) == len(got) and all(
        len(e) == len(g) and all(close(x, y, t) for x, y, t in zip(e, g, tols))
        for e, g in zip(expected, got)
    )


type_of = {e["FirmID"]: e["Type"] for e in raw("firms")}

groups = defaultdict(lambda: {"firms": set(), "n": 0, "fund": 0.0, "co": 0.0})
for p in raw("ventures"):
    for ent in p["FirmData"]:
        g = groups[type_of.get(ent["FirmID"], "Not listed")]
        g["firms"].add(ent["FirmID"])
        g["n"] += 1
        g["fund"] += p["HouseMoney"] or 0
        g["co"] += p["OutsideMoney"] or 0

expected = [
    (label, len(g["firms"]), g["n"], g["fund"], g["co"] / g["fund"])
    for label, g in sorted(groups.items(), key=lambda kv: -kv[1]["n"])
]
# ratio rounded to two decimals in SQL: allow half a unit of the last place
print("match:", match(expected, sql_rows(), (0, 0, 0, 0.01, 0.00500001)))
