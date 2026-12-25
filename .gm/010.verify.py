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



published = {e["FirmID"]: (e["ShortName"], e["Approved"] or 0, e["HouseMoney"] or 0.0) for e in raw("firms")}
listed = {}
for p in raw("ventures"):
    for ent in p["FirmData"]:
        acr, n, total = listed.get(ent["FirmID"], (ent["ShortName"], 0, 0.0))
        listed[ent["FirmID"]] = (acr, n + 1, total + p["HouseMoney"])
expected = []
for eid in set(published) | set(listed):
    acr, pn, pusd = published.get(eid, (None, 0, 0.0))
    lacr, ln, lusd = listed.get(eid, (None, 0, 0.0))
    if pn != ln or abs(pusd - lusd) > 1:
        expected.append((acr or lacr, pn, ln, pusd, lusd, pusd - lusd))
expected.sort(key=lambda r: (-abs(r[5]), r[0]))
compare(expected, ordered=True)
