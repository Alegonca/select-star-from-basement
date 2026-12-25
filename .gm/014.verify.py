"""Recompute case 014 in plain Python from records/ and compare with .gm/014.sql."""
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
CASE = "014"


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


ventures = sorted(load("ventures"), key=lambda p: (p["MeetingDate"], p["VentureRef"]))
expected = []
total = 0.0
STEP = 5_000_000_000
for p in ventures:
    before = total
    total += p["HouseMoney"]
    if total // STEP > before // STEP:
        expected.append(((total // STEP) * 5, p["VentureRef"], p["MeetingDate"], total))
report(expected[::-1])  # largest mark first
