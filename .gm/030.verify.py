"""Recompute case 030 in plain Python from records/ and compare with .gm/030.sql. Prints only the verdict."""
import json
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import duckdb

CASE = "030"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build_db import DB, RAW  # noqa: E402  (BASEMENT_DB and BASEMENT_RAW move them, for tests)


def raw(name):
    return json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))


def norm(v):
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, str):
        return v.strip()
    try:
        return float(v)
    except (TypeError, ValueError):
        return str(v)


def same(a, b):
    if isinstance(a, float) and isinstance(b, float):
        return abs(a - b) <= 0.01
    return type(a) == type(b) and a == b


def key(row):
    return tuple(
        (0, "") if v is None else (1, f"{round(v, 1):020.1f}") if isinstance(v, float) else (2, str(v))
        for v in row
    )


def compare(expected):
    sql = (ROOT / ".gm" / f"{CASE}.sql").read_text(encoding="utf-8")
    con = duckdb.connect(str(DB), read_only=True)
    got = [tuple(norm(v) for v in r) for r in con.execute(sql).fetchall()]
    exp = [tuple(norm(v) for v in r) for r in expected]
    if "-- ordered" not in sql.splitlines()[0]:
        got, exp = sorted(got, key=key), sorted(exp, key=key)
    ok = len(got) == len(exp) and all(
        len(a) == len(b) and all(same(x, y) for x, y in zip(a, b)) for a, b in zip(got, exp)
    )
    print(f"match: {ok}")


def half_up(x, places=1):
    return float(Decimal(x).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


COLUMNS = [
    ("ventures", "MeetingDate"),
    ("ventures", "LastEditedOn"),
    ("firms", "RegisteredOn"),
    ("loans", "SentOn"),
    ("loans", "ApprovedOn"),
    ("loans", "BatchDate"),
    ("loans", "SignedOn"),
    ("loans", "StartedOn"),
]


def main():
    data = {t: raw(t) for t in {t for t, _ in COLUMNS}}
    out = []
    for table, col in COLUMNS:
        values = [r[col] for r in data[table]]
        present = [v for v in values if v is not None]
        days = [v[:10] for v in present]
        with_time = sum(1 for v in present if len(v) > 10 and v[11:19] != "00:00:00")
        n, missing = len(values), len(values) - len(present)
        pct = half_up(Decimal(100 * missing) / Decimal(n))
        out.append(
            (f"{table}.{col}", n, missing, pct, min(days), max(days), with_time,
             "TIMESTAMP" if with_time else "DATE")
        )
    out.sort(key=lambda t: (-t[3], t[0]))
    compare(out)


main()
