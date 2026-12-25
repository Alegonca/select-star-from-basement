"""Recompute case 003 in plain Python from records/ and compare with .gm/003.sql.

    uv run python .gm/003.verify.py

Prints only whether the two agree.
"""
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build_db import DB, RAW  # noqa: E402  (BASEMENT_DB and BASEMENT_RAW move them, for tests)


def raw(name):
    return json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))


def sql_rows():
    con = duckdb.connect(str(DB), read_only=True)
    return con.execute((ROOT / ".gm" / "003.sql").read_text(encoding="utf-8")).fetchall()


def close(a, b, tol):
    if isinstance(a, str) or isinstance(b, str) or a is None or b is None:
        return a == b
    return abs(float(a) - float(b)) <= tol


def match(expected, got, tols):
    """expected holds unrounded values; tols gives the allowed gap per column."""
    return len(expected) == len(got) and all(
        len(e) == len(g) and all(close(x, y, t) for x, y, t in zip(e, g, tols))
        for e, g in zip(expected, got)
    )


def day(text):
    return date.fromisoformat(text[:10])


def period(d):
    if d <= date(1979, 12, 31):
        return "up to 1979"
    if d <= date(1983, 12, 31):
        return "1980 to 1983"
    return "1984 onwards"


groups = defaultdict(lambda: {"n": 0, "total": 0.0, "days": []})
for r in raw("loans"):
    approved = day(r["ApprovedOn"])
    g = groups[period(approved)]
    g["n"] += 1
    g["total"] += r["AmountLent"] or 0
    if r.get("SentOn"):
        g["days"].append((approved - day(r["SentOn"])).days)

expected = [
    (label, groups[label]["n"], groups[label]["total"],
     sum(groups[label]["days"]) / len(groups[label]["days"]))
    for label in ("1984 onwards", "1980 to 1983", "up to 1979")
]
print("match:", match(expected, sql_rows(), (0, 0, 0.01, 0.0500001)))
