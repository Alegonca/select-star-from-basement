import json
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build_db import DB, RAW  # noqa: E402  (BASEMENT_DB and BASEMENT_RAW move them, for tests)
NNN = Path(__file__).name.split(".")[0]


def raw(name):
    return json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)) <= 0.01
    return a == b


def compare(expected, ordered):
    text = (ROOT / ".gm" / f"{NNN}.sql").read_text(encoding="utf-8")
    con = duckdb.connect(str(DB), read_only=True)
    got = [tuple(r) for r in con.execute(text).fetchall()]
    if not ordered:
        got, expected = sorted(got, key=lambda r: str(r[0])), sorted(expected, key=lambda r: str(r[0]))
    ok = len(got) == len(expected) and all(
        len(g) == len(e) and all(same(x, y) for x, y in zip(g, e)) for g, e in zip(got, expected)
    )
    print(f"match: {ok}")


import datetime as dt  # noqa: E402
import statistics  # noqa: E402

kind = {f["FirmID"]: f["Type"] for f in raw("firms")}
seen = {}
for x in raw("visits"):
    seen.setdefault(x["VentureID"], []).append(x["VisitedOn"])
rows = {}
for p in raw("ventures"):
    after = [d for d in seen.get(p["VentureID"], []) if d >= p["MeetingDate"]]
    days = (dt.date.fromisoformat(min(after)) - dt.date.fromisoformat(p["MeetingDate"][:10])).days if after else None
    for f in p["FirmData"]:
        rows.setdefault(kind.get(f["FirmID"], "Not listed"), []).append(days)
expected = []
for k, waits in rows.items():
    known = [d for d in waits if d is not None]
    expected.append((k, len(waits), len(known), float(statistics.median(known)), len(waits) - len(known)))
compare(sorted(expected, key=lambda r: -r[1]), ordered=True)
