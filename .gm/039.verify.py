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



where = {c["CountryID"]: (c["Region"], c["Subregion"]) for c in raw("countries")}
lands, works = {}, {}
for i, (r, s) in where.items():
    for key in ((r, "All"), (r, s)):
        lands.setdefault(key, set()).add(i)
for p in raw("ventures"):
    for c in p["Countries"]:
        r, s = where[c["CountryID"]]
        for key in ((r, "All"), (r, s)):
            works.setdefault(key, set()).add(p["VentureID"])
expected = [(*k, len(lands[k]), len(works.get(k, ()))) for k in sorted(lands, key=lambda k: (k[0], k[1] != "All", k[1]))]
compare(expected, ordered=True)
