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


name = {s["StaffID"]: s["Name"] for s in raw("staff")}
sheet = {}
for b in raw("votes"):
    if b["Vote"] in ("For", "Against"):
        sheet.setdefault(b["VentureID"], []).append((name[b["StaffID"]], b["Vote"]))
pairs = {}
for hands in sheet.values():
    for a, va in hands:
        for b, vb in hands:
            if a < b:
                n, same_way = pairs.get((a, b), (0, 0))
                pairs[a, b] = (n + 1, same_way + (va == vb))
expected = [(a, b, n, k, int(1000 * k / n + 0.5) / 10) for (a, b), (n, k) in pairs.items() if n >= 80]
compare(sorted(expected, key=lambda r: (-r[4], r[0], r[1])), ordered=True)
