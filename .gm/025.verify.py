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


islands = {c["CountryID"]: c["Island"] in (1, True) for c in raw("countries")}
g = {}
for r in raw("loans"):
    # a country missing from the countries file is not a Island according to that file
    flags = [islands.get(c["CountryID"], False) for c in (r["Country"] or [])]
    x = g.setdefault(r["Type"], [0, 0, 0, 0])
    x[0] += 1
    x[1] += r["Island"] in (1, True)      # published as true/false in one copy of the records, 0/1 in another
    x[2] += bool(flags) and any(flags)
    x[3] += bool(flags) and all(flags)
expected = [(t, *v) for t, v in g.items()]
compare(expected, ordered=False)
