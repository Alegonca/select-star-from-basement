"""Recompute case 019 in plain Python from records/ and compare with .gm/019.sql. Prints only the verdict."""
import json
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import duckdb

CASE = "019"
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
    meeting_date = {}
    for p in ventures:
        meeting_date.setdefault(p["Meeting"], p["MeetingDate"])
        assert meeting_date[p["Meeting"]] == p["MeetingDate"]
    order = sorted(meeting_date, key=lambda bm: meeting_date[bm])
    seq = {bm: i for i, bm in enumerate(order)}

    per = {}  # firm -> seq -> [ventures, total]
    for p in ventures:
        cell = per.setdefault(p["LeadFirm"], {}).setdefault(seq[p["Meeting"]], [0, 0.0])
        cell[0] += 1
        cell[1] += p["HouseMoney"]

    rows = []
    for firm, cells in per.items():
        run = []
        for s in sorted(cells) + [None]:
            if run and (s is None or s != run[-1] + 1):
                if len(run) >= 3:
                    rows.append((
                        firm, order[run[0]], order[run[-1]], len(run),
                        sum(cells[i][0] for i in run), sum(cells[i][1] for i in run), run[0],
                    ))
                run = []
            if s is not None:
                run.append(s)
    rows.sort(key=lambda r: (-r[3], r[0], -r[6]))
    compare([r[:6] for r in rows])


main()
