"""Recompute case 016 in plain Python from records/ and compare with .gm/016.sql. Prints only the verdict."""
import json
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import duckdb

CASE = "016"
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



def main():
    from collections import Counter
    loans = raw("loans")
    # code -> name: the name most loans with that code carry
    seen = {}
    for g in loans:
        code = g["RegionCode"].split(",")[0].strip()
        if g["Region"]:
            seen.setdefault(code, Counter())[g["Region"]] += 1
    names = {code: c.most_common(1)[0][0] for code, c in seen.items()}
    tally = {}
    for g in loans:
        code = g["RegionCode"].split(",")[0].strip()
        t = tally.setdefault(names[code], {"n": 0, "finished": 0, "Paying Out": 0, "Cancelled": 0, "other": 0})
        t["n"] += 1
        if g["Status"] in ("Repaid", "Closed"):
            t["finished"] += 1
        elif g["Status"] in ("Paying Out", "Cancelled"):
            t[g["Status"]] += 1
        else:
            t["other"] += 1
    rows = [(name, t["n"], t["finished"], t["Paying Out"], t["Cancelled"], t["other"]) for name, t in tally.items()]
    assert len(rows) == 4
    assert len({r[1] for r in rows}) == len(rows)  # no ties in the sort key
    rows.sort(key=lambda r: -r[1])
    compare(rows)


main()
