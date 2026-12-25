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


LINKS = """payments.VentureID -> ventures.VentureID
results.VentureID -> ventures.VentureID
votes.VentureID -> ventures.VentureID
votes.StaffID -> staff.StaffID
visits.VisitorID -> staff.StaffID
visits.CountryID -> countries.CountryID
letters.VentureID -> ventures.VentureID
letters.AnsweredBy -> staff.StaffID
expenses.VisitID -> visits.VisitID
meetings.ChairID -> staff.StaffID
loans.FirmID -> firms.FirmID"""


def verdict(empty, nowhere):
    return "cut" if nowhere else "loose" if empty else "tight"


lines = []
for line in LINKS.splitlines():
    left, right = line.split(" -> ")
    (cabinet, col), (other, key) = left.split("."), right.split(".")
    lines.append((f"{left} -> {other}", [r[col] for r in raw(cabinet)], {r[key] for r in raw(other)}))
lines.append(("venture_firms.FirmID -> firms", [f["FirmID"] for p in raw("ventures") for f in p["FirmData"]], {f["FirmID"] for f in raw("firms")}))
expected = []
for name, numbers, known in lines:
    empty, nowhere = sum(n is None for n in numbers), sum(n is not None and n not in known for n in numbers)
    expected.append((name, len(numbers), empty, nowhere, verdict(empty, nowhere)))
compare(expected, ordered=False)
