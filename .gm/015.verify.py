"""Recompute case 015 in plain Python from records/ and compare with .gm/015.sql."""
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
CASE = "015"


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


ventures = load("ventures")
count = defaultdict(int)
money = defaultdict(list)
first_year = {}
for p in ventures:
    y = day(p["MeetingDate"]).year
    count[y] += 1
    money[y].append(p["HouseMoney"])
    for c in p["Countries"]:
        cid = c["CountryID"]
        if cid not in first_year or y < first_year[cid]:
            first_year[cid] = y
expected = []
cum_total = 0.0
cum_countries = 0
for y in sorted(count):
    total = math.fsum(money[y])
    new = sum(1 for v in first_year.values() if v == y)
    cum_total += total
    cum_countries += new
    expected.append((y, count[y], total, cum_total, new, cum_countries))
report(expected[::-1])  # latest year first
