"""Recompute case 004 in plain Python from records/ and compare with .gm/004.sql.

    uv run python .gm/004.verify.py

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
    return con.execute((ROOT / ".gm" / "004.sql").read_text(encoding="utf-8")).fetchall()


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


groups = defaultdict(lambda: {"n": 0, "countries": set(), "total": 0.0})
for p in raw("ventures"):
    g = groups[p["Trade"]]
    g["n"] += 1
    g["total"] += p["HouseMoney"] or 0
    g["countries"].update(c["CountryID"] for c in p["Countries"])

expected = [
    (trade, g["n"], len(g["countries"]), g["total"])
    for trade, g in sorted(groups.items(), key=lambda kv: -kv[1]["total"])
]
print("match:", match(expected, sql_rows(), (0, 0, 0, 0.01)))
