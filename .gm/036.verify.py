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



people = {s["StaffID"]: s for s in raw("staff")}
top = next(i for i, s in people.items() if s["ManagerID"] is None)


def head_of(i):
    while people[i]["ManagerID"] != top:
        i = people[i]["ManagerID"]
    return i


expected = []
for h, head in people.items():
    if head["ManagerID"] != top:
        continue
    team = [s for i, s in people.items() if i not in (h, top) and head_of(i) == h and s["LeftOn"] is None]
    expected.append((head["Name"], head["Floor"], sum(s["ManagerID"] == h for s in team), len(team), sum(s["Salary"] for s in team)))
expected.sort(key=lambda r: (-r[3], r[0]))
compare(expected, ordered=True)
