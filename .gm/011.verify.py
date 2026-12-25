"""Recompute case 011 in plain Python from records/ and compare with .gm/011.sql."""
import json
import sys
import math
import statistics
from collections import defaultdict
from datetime import date
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build_db import DB, RAW  # noqa: E402  (BASEMENT_DB and BASEMENT_RAW move them, for tests)
CASE = "011"


def load(name):
    return json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))


def same(a, b):
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, str) or isinstance(b, str):
        return str(a) == str(b)
    return abs(float(a) - float(b)) <= 0.01


def sql_rows():
    con = duckdb.connect(str(DB), read_only=True)
    return con.execute((ROOT / ".gm" / f"{CASE}.sql").read_text(encoding="utf-8")).fetchall()


def report(expected):
    got = sql_rows()
    ok = len(got) == len(expected) and all(
        len(g) == len(e) and all(same(x, y) for x, y in zip(g, e)) for g, e in zip(got, expected)
    )
    print(f"match: {ok}")


def day(text):
    return date.fromisoformat(text[:10]) if text else None


groups = defaultdict(list)
for p in load("ventures"):
    groups[(p["Trade"], p["Ownership"])].append(p)
expected = []
for (trade, ownership), plist in groups.items():
    for p in plist:
        bigger = sum(1 for q in plist if q["HouseMoney"] > p["HouseMoney"])
        if bigger + 1 <= 3:
            expected.append((trade, ownership, bigger + 1, p["VentureRef"], p["HouseMoney"]))
expected.sort(key=lambda r: (r[0], r[1], r[2], r[3]))
report(expected)
