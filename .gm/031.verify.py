"""Recompute case 031 in plain Python from records/ and compare with .gm/031.sql. Prints only the verdict."""
import json
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import duckdb

CASE = "031"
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
    tags = {}  # TagID -> (Label, ParentTagID)
    for p in raw("ventures"):
        for t in p["Tags"]:
            tags[t["TagID"]] = (t["Label"], t["ParentTagID"])
    for r in raw("loans"):
        for t in r["Topics"]:
            tags[t["TagID"]] = (t["Label"], t["ParentTagID"])
        for t in r["Tags"]:
            tags.setdefault(t["TagID"], (t["Label"], None))
    origin = {k: "listed" for k in tags}
    for label, parent in list(tags.values()):
        if parent is not None and parent not in tags:
            tags[parent] = (None, None)
            origin[parent] = "placeholder"
    out = []
    for tag_id in sorted(tags):
        label, parent = tags[tag_id]
        at, depth = tag_id, 0
        while tags[at][1] is not None:
            at = tags[at][1]
            depth += 1
            if depth > 1000:
                raise RuntimeError("cycle")
        out.append((tag_id, label, parent, at, depth, origin[tag_id]))
    compare(out)


main()
