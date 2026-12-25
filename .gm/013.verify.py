"""Recompute case 013 in plain Python from records/ and compare with .gm/013.sql."""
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
CASE = "013"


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


loans = defaultdict(int)
to_approval = defaultdict(list)
to_effective = defaultdict(list)
missing = defaultdict(int)
for r in load("loans"):
    s, a, e = day(r["SentOn"]), day(r["ApprovedOn"]), day(r["StartedOn"])
    y = a.year
    loans[y] += 1
    if s is not None and s <= a:
        to_approval[y].append((a - s).days)
    if e is None:
        missing[y] += 1
    elif e >= a:
        to_effective[y].append((e - a).days)
def median(days):
    return statistics.median(days) if days else None      # a year with nothing to measure yet


expected = [
    (y, loans[y], median(to_approval[y]), median(to_effective[y]), missing[y])
    for y in sorted(loans, reverse=True)
]
report(expected)
