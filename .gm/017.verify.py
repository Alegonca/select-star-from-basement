"""Recompute case 017 in plain Python from records/ and compare with .gm/017.sql. Prints only the verdict."""
import json
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import duckdb

CASE = "017"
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
    by_country = {}
    for g in raw("loans"):
        if len(g["Country"]) != 1:
            continue
        by_country.setdefault(g["Country"][0]["CountryID"], []).append(g)
    rows = []
    for loans in by_country.values():
        top = max(loans, key=lambda g: (g["ApprovedOn"], g["AmountLent"]))
        # the tie-break must be decisive
        assert sum(
            1 for g in loans
            if (g["ApprovedOn"], g["AmountLent"]) == (top["ApprovedOn"], top["AmountLent"])
        ) == 1
        rows.append((
            top["Country"][0]["CountryName"], len(loans), top["ApprovedOn"][:10],
            top["Status"], top["AmountLent"],
        ))
    compare(rows)


main()
