"""Recompute case 012 in plain Python from records/ and compare with .gm/012.sql."""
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
CASE = "012"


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


count = defaultdict(int)
money = defaultdict(list)
for p in load("ventures"):
    if p["Trade"] == "Food" and p["Ownership"] == "Private":
        y = day(p["MeetingDate"]).year
        count[y] += 1
        money[y].append(p["HouseMoney"])
expected = []
previous = None
for y in range(1975, 1987):
    total = math.fsum(money[y])
    expected.append((y, count[y], total, None if previous is None else total - previous))
    previous = total
report(expected[::-1])  # latest year first
