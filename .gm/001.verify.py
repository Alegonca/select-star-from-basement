import json
import sys
from collections import defaultdict
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build_db import DB, RAW  # noqa: E402  (BASEMENT_DB and BASEMENT_RAW move them, for tests)
rows = json.loads((RAW / "loans.json").read_text(encoding="utf-8"))
g = defaultdict(lambda: [0, 0.0, 0.0, 0.0])
for r in rows:
    x = g[r["Status"]]
    x[0] += 1
    x[1] += r.get("AmountAsked") or 0
    x[2] += r.get("AmountLent") or 0
    x[3] += r.get("AmountPaid") or 0
py = sorted(((k, v[0], v[1], v[2], v[3] * 100 / v[2] if v[2] else 0.0) for k, v in g.items()), key=lambda t: -t[1])
con = duckdb.connect(str(DB), read_only=True)
sql = con.execute((ROOT / ".gm/001.sql").read_text(encoding="utf-8")).fetchall()
ok = (
    len({t[1] for t in py}) == len(py)  # no ties in the sort key
    and len(py) == len(sql)
    and all(
        a[0] == b[0] and a[1] == b[1] and b[2] is not None and b[4] is not None
        and abs(a[2] - b[2]) < 0.01 and abs(a[3] - b[3]) < 0.01 and abs(a[4] - b[4]) < 0.0500001
        for a, b in zip(py, sql)
    )
)
print("match:", ok)
