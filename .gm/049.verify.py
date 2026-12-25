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


kind = {f["FirmID"]: f["Type"] for f in raw("firms")}
venture, loan = {}, {}
for p in raw("ventures"):
    for f in p["FirmData"]:
        for c in p["Countries"]:
            k = (f["FirmID"], c["CountryID"])
            venture[k] = min(venture.get(k, "9"), p["MeetingDate"][:10])
for g in raw("loans"):
    for c in g["Country"]:
        k = (g["FirmID"], c["CountryID"])
        loan[k] = min(loan.get(k, "9"), g["ApprovedOn"][:10])
rows = {}
for k, day in venture.items():
    if k[0] in kind:
        r = rows.setdefault(kind[k[0]], [0, 0, 0, 0])
        r[0] += 1
        r[3 if k not in loan else 1 if loan[k] < day else 2] += 1
compare([(t, *r) for t, r in rows.items()], ordered=False)
