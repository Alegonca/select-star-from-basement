"""Recompute case 020 in plain Python from records/ and compare with .gm/020.sql. Prints only the verdict."""
import json
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import duckdb

CASE = "020"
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
    ventures = raw("ventures")
    parent = {}
    carriers = {}  # tag -> set of ventures
    for p in ventures:
        for t in p["Tags"]:
            parent[t["TagID"]] = t["ParentTagID"]
            carriers.setdefault(t["TagID"], set()).add(p["VentureID"])
    budget = {p["VentureID"]: p["HouseMoney"] for p in ventures}

    branches = {}  # missing parent -> [children, descendants, set of ventures]
    for tag in parent:
        depth, cur = 1, tag
        while parent[cur] is not None and parent[cur] in parent:
            cur = parent[cur]
            depth += 1
        top = parent[cur]
        if top is None:
            continue  # the chain ends at a real top-level tag
        b = branches.setdefault(top, [0, 0, set()])
        b[0] += depth == 1
        b[1] += 1
        b[2] |= carriers[tag]
    rows = [
        (top, b[0], b[1], len(b[2]), sum(budget[i] for i in b[2]))
        for top, b in branches.items()
    ]
    rows.sort(key=lambda r: (-r[3], r[0]))
    compare(rows)


main()
