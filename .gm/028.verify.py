"""Recompute case 028 in plain Python from records/ and compare with .gm/028.sql. Prints only the verdict."""
import json
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import duckdb

CASE = "028"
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
    ventures, firms, loans = raw("ventures"), raw("firms"), raw("loans")
    tag_rows = [t for p in ventures for t in p["Tags"]]
    rules = [
        ("ventures: Meeting -> MeetingDate", ventures, "Meeting", "MeetingDate"),
        ("firms: Code2 -> Country", firms, "Code2", "Country"),
        ("venture_tags: Label -> TagID", tag_rows, "Label", "TagID"),
        ("loans: PartnerID -> PartnerName", loans, "PartnerID", "PartnerName"),
        ("loans: BatchNumber -> BatchDate", loans, "BatchNumber", "BatchDate"),
        ("loans: RegionCode -> Region", loans, "RegionCode", "Region"),
        ("loans: Region -> RegionCode", loans, "Region", "RegionCode"),
        ("loans: AgreementRef -> AgreementType", loans, "AgreementRef", "AgreementType"),
    ]
    out = []
    for label, rows, lhs, rhs in rules:
        values = defaultdict(set)
        counts = defaultdict(int)
        for r in rows:
            if r[lhs] is None:
                continue
            values[r[lhs]].add(r[rhs])  # None stays in the set as a value of its own
            counts[r[lhs]] += 1
        breaking = [k for k, s in values.items() if len(s) > 1]
        out.append((label, len(values), len(breaking), sum(counts[k] for k in breaking)))
    compare(out)


main()
