"""Recompute case 027 in plain Python from records/ and compare with .gm/027.sql. Prints only the verdict."""
import json
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import duckdb

CASE = "027"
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


CANDIDATES = [
    ("LoanID",),
    ("FileLink",),
    ("AgreementRef",),
    ("LoanTitle",),
    ("AgreementRef", "ApprovedOn"),
    ("AgreementRef", "SentOn"),
    ("LoanTitle", "SentOn"),
    ("AgreementRef", "LoanTitle", "SentOn"),
]


def main():
    rows = raw("loans")
    out = []
    for cols in CANDIDATES:
        missing = 0
        seen = defaultdict(int)
        for r in rows:
            combo = tuple(r[c] for c in cols)
            if any(v is None for v in combo):
                missing += 1
            else:
                seen[combo] += 1
        sharing = sum(n for n in seen.values() if n > 1)
        verdict = "key" if missing == 0 and sharing == 0 else "not a key"
        out.append((" + ".join(cols), missing, sharing, verdict))
    compare(out)


main()
