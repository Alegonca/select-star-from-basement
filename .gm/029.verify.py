"""Recompute case 029 in plain Python from records/ and compare with .gm/029.sql. Prints only the verdict."""
import json
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import duckdb

CASE = "029"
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
    region_of = {c["CountryID"]: c["Region"] for c in raw("countries")}
    tally = defaultdict(lambda: [0, 0, 0, 0])

    def add(tbl, country_ids, stored):
        # a listed country that is missing from the countries file has no region to offer
        derived = {region_of[i] for i in country_ids if i in region_of}
        size = "none" if not country_ids else "one" if len(country_ids) == 1 else "several"
        t = tally[(tbl, size)]
        t[0] += 1
        if not stored or not derived:
            t[3] += 1
        elif stored == derived:
            t[1] += 1
        elif stored < derived:
            t[2] += 1
        else:
            t[3] += 1

    for p in raw("ventures"):
        stored = {x["Name"] for x in p["RegionList"] if x["Name"] is not None}
        add("ventures", [c["CountryID"] for c in p["Countries"]], stored)
    for r in raw("loans"):
        stored = {r["Region"]} if r["Region"] is not None else set()
        add("loans", [c["CountryID"] for c in (r["Country"] or [])], stored)
    compare([(tbl, size, *t) for (tbl, size), t in tally.items()])


main()
