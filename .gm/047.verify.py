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


firm, reach, seen, total = {}, {}, {}, {}
for p in raw("ventures"):
    for f in p["FirmData"]:
        firm.setdefault(p["VentureID"], []).append(f["ShortName"])
        reach.setdefault(f["ShortName"], set()).update(c["CountryID"] for c in p["Countries"])
for x in raw("visits"):
    for name in firm[x["VentureID"]]:
        k = (name, x["CountryID"])
        seen[k] = min(seen.get(k, x["VisitedOn"]), x["VisitedOn"])
        total[name] = total.get(name, 0) + 1
expected = [(n, len(cs), total[n], max(seen[n, c] for c in cs)) for n, cs in reach.items() if len(cs) >= 2 and all((n, c) in seen for c in cs)]
compare(sorted(expected, key=lambda r: (-r[1], r[0])), ordered=True)
