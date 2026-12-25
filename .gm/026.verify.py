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


with_fa = {e["FirmID"] for p in raw("ventures") for e in p["FirmData"]}
g = {}
for r in raw("loans"):
    eid = r["FirmID"]
    x = g.setdefault("Both" if eid is not None and eid in with_fa else "Starter loans only", [0, set(), 0.0])
    x[0] += 1
    if eid is not None:
        x[1].add(eid)
    x[2] += r["AmountLent"]
expected = [(k, v[0], len(v[1]), v[2]) for k, v in g.items()]
compare(expected, ordered=False)
