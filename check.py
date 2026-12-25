"""Compare save/answers/NNN.sql with the game master's result. Prints a verdict only.

    uv run check.py 001

Rules: column names are ignored, column order matters, numbers match within
0.01, row order is ignored unless the case asks for one. An answer that matches is
also tried on the case's shadows, if it has any (see "shadows" below).

    uv run check.py --shadows     game master's self-test of every shadow file (a shadow that plants nothing
                                  on this machine's records is a note, not a PROBLEM)
    uv run check.py --data        every case, drill, worked example and orientation step against today's records

The records come with the game, but anyone may make their own with make_records.py.
--data (run by itself after every build) says which cases and drills still stand on them. It prints
a verdict and a reason category per item, never a row, a value or a line of a solution.
"""
import re
import sys
from pathlib import Path

import duckdb

import build_db

ROOT = Path(__file__).parent


def read_sql_file(path: Path) -> str:
    """Read a query file in whatever encoding an editor saved it."""
    raw = path.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff") or b"\x00" in raw[:200]:
        return raw.decode("utf-16", errors="replace")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeError:
        return raw.decode("cp1252", errors="replace")


SECONDS = 30      # a query that runs longer is stopped: a recursion with no end, a join with no ON


def leash(con):
    """Keep a runaway query from filling the disk or the memory."""
    import tempfile
    scratch = (Path(tempfile.gettempdir()) / "basement_duckdb").as_posix()
    for setting in (f"SET temp_directory='{scratch}'", "SET memory_limit='2GB'", "SET max_temp_directory_size='2GB'"):
        try:
            con.execute(setting)
        except duckdb.Error:
            pass
    return con


def timed(con, fn):
    """Run fn(); interrupt the connection if it takes longer than SECONDS."""
    import threading
    if not hasattr(con, "interrupt"):                 # a stand-in connection (simulate.py) keeps its own time
        return fn()
    timer = threading.Timer(SECONDS, con.interrupt)
    timer.start()
    try:
        return fn()
    finally:
        timer.cancel()


def run(con, path: Path):
    rows = timed(con, lambda: con.execute(read_sql_file(path)).fetchall())
    return [tuple(norm(v) for v in row) for row in rows]


def norm(v):
    if isinstance(v, bool) or v is None:
        return v
    try:
        return float(v) if not isinstance(v, str) else v.strip()
    except (TypeError, ValueError):
        return str(v)


def same(a, b) -> bool:
    if isinstance(a, float) and isinstance(b, float):
        return abs(a - b) <= 0.01
    return type(a) == type(b) and a == b


def rows_equal(r1, r2) -> bool:
    return len(r1) == len(r2) and all(same(a, b) for a, b in zip(r1, r2))


def key(row):
    return tuple(
        (0, "") if v is None else (1, f"{round(v, 1):020.1f}") if isinstance(v, float) else (2, str(v))
        for v in row
    )


def compare(got, expected, ordered: bool) -> str:
    """The verdict for one result against another."""
    if got and expected and len(got[0]) != len(expected[0]):
        more = "too many" if len(got[0]) > len(expected[0]) else "too few"
        return f"WRONG: {more} columns"
    if len(got) > len(expected):
        return "WRONG: too many rows"
    if len(got) < len(expected):
        return "WRONG: too few rows"
    if all(rows_equal(a, b) for a, b in zip(got, expected)):
        return "CORRECT"
    if all(rows_equal(a, b) for a, b in zip(sorted(got, key=key), sorted(expected, key=key))):
        return "WRONG: right rows, wrong order" if ordered else "CORRECT"
    return "WRONG: right number of rows, wrong values"


# ------------------------------------------------------------------ shadows
# An answer can match today's records without being right: the snapshot may simply hold no row where
# the flaw shows. A case may therefore carry .gm/NNN.shadow.sql: one or more blocks, each a comment
# line `-- say: <one sentence for the player>` followed by statements that plant such rows in a
# throwaway in-memory copy of the database. An answer that matches on the real data is run on each
# shadow too; if it parts ways with the reference there, it was right by luck. casebook.duckdb and
# records/ are never written to. Row order is ignored on a shadow unless the block says
# `-- say (order): ...`, which is for blocks whose whole point is a tie-break.

LUCK = "WRONG: right on today's records, by luck"
UNSOUND = "a shadow refuses a known-good answer"
NO_RAW = "not recounted: the raw files are not on this machine"
BLUNT = ("trap no longer bites", "trap does not run", "trap passes or fails by luck")
IDLE = "a shadow changes nothing on these records"            # noted, never withheld: the case is judged as before
NO_ROW = "a shadow statement finds no row to change"
SAY = re.compile(r"^--\s*say\s*(\(order\))?\s*:\s*(.+?)\s*$", re.I)
_expected = {}    # (case, block number, file times) -> the reference's rows on that shadow


def shadow_blocks(case: str) -> list:
    """[(sentence, statements, order matters)] from .gm/NNN.shadow.sql; [] if the case has none."""
    path = ROOT / ".gm" / f"{case}.shadow.sql"
    if not path.is_file():
        return []
    blocks = []
    for line in read_sql_file(path).splitlines():
        m = SAY.match(line.strip())
        if m:
            blocks.append([m.group(2), [], bool(m.group(1))])
        elif blocks and not line.strip().startswith("--"):
            blocks[-1][1].append(line)
    return [(say, "\n".join(lines), order) for say, lines, order in blocks if "".join(lines).strip()]


def shadow_con(statements: str, tally: list = None):
    """An in-memory copy of the database, named like the real one, with the block's rows planted."""
    con = leash(duckdb.connect(":memory:"))
    try:
        con.execute("ATTACH ':memory:' AS casebook")
        con.execute(f"ATTACH '{build_db.DB.as_posix()}' AS today (READ_ONLY)")
        con.execute("COPY FROM DATABASE today TO casebook")
        con.execute("DETACH today")
        con.execute("USE casebook")
        if tally is None:
            timed(con, lambda: con.execute(statements))
        else:
            tally.extend(planted(con, statements))
    except BaseException:
        con.close()
        raise
    return con


def fingerprint(con) -> list:
    """One (table, rows, checksum) per table of the copy: equal before and after means nothing was planted."""
    out = []
    for (name,) in con.execute("SELECT table_name FROM duckdb_tables() WHERE database_name = 'casebook' ORDER BY 1").fetchall():
        out.append((name,) + con.execute(f'SELECT count(*), bit_xor(hash(t)) FROM "{name}" AS t').fetchone())
    return out


def planted(con, statements: str) -> list:
    """Run a block one statement at a time and return what it did, as categories (IDLE, NO_ROW); [] if it bit.

    A shadow picks the rows it bends by an id, a name or a date. On a copy of the records that no longer holds
    them the statements still run, touch nothing, and the shadow agrees with every answer: a silent no-op."""
    before = fingerprint(con)
    found, reshaped = set(), False
    for st in con.extract_statements(statements):
        got = timed(con, lambda: con.execute(st).fetchall())
        if st.type.name in ("INSERT", "UPDATE", "DELETE"):
            if got and got[0] and got[0][0] == 0:
                found.add(NO_ROW)
        else:
            reshaped = True                      # a table rebuilt in another order holds the same rows on purpose
    if not reshaped and fingerprint(con) == before:
        found = {IDLE}
    return sorted(found)


def shadow_idle(case: str) -> list:
    """The categories (IDLE, NO_ROW) that apply to a case's shadow blocks on these records. Never a row."""
    found = set()
    for _, statements, _ in shadow_blocks(case):
        tally = []
        try:
            shadow_con(statements, tally).close()
        except duckdb.Error:
            continue                             # a block that does not build is reported as such elsewhere
        found.update(tally)
    return sorted(found)


def shadow_runs(case: str, answer: Path):
    """For each block: (sentence, None or the verdict there, None or why the block could not judge)."""
    blocks = shadow_blocks(case)
    if not blocks:
        return
    solution = ROOT / ".gm" / f"{case}.sql"
    ordered = "-- ordered" in read_sql_file(solution).splitlines()[0]
    stamp = tuple(f.stat().st_mtime_ns for f in (solution, ROOT / ".gm" / f"{case}.shadow.sql", build_db.DB))
    for i, (say, statements, order) in enumerate(blocks):
        try:
            con = shadow_con(statements)
        except duckdb.Error as e:
            yield say, None, f"shadow does not build: {e}"
            continue
        try:
            k = (case, i, stamp)
            if k not in _expected:
                try:
                    _expected[k] = run(con, solution)
                except duckdb.Error as e:
                    yield say, None, f"reference does not run: {e}"
                    continue
            try:
                got = run(con, answer)
            except duckdb.Error:
                yield say, None, "answer does not run"       # it ran on the real data: not held against it
                continue
        finally:
            con.close()
        yield say, compare(got, _expected[k], ordered and order), None


def judge(case: str, answer: Path) -> str:
    """Return a verdict string. Raises duckdb.Error if the answer does not run."""
    solution = ROOT / ".gm" / f"{case}.sql"
    con = leash(duckdb.connect(str(build_db.DB), read_only=True))
    try:
        ordered = "-- ordered" in read_sql_file(solution).splitlines()[0]
        expected = run(con, solution)
        got = run(con, answer)
    finally:
        con.close()
    verdict = compare(got, expected, ordered)
    # a shadow that refuses a known-good answer on the records this machine holds cannot be trusted with the
    # player's answer either: the data check has noted it, and the case is judged on the real records alone
    unsound = UNSOUND in _health.get("cases", {}).get(case, {}).get("notes", [])
    if verdict == "CORRECT" and not unsound:
        for say, there, _ in shadow_runs(case, answer):
            if there not in (None, "CORRECT"):
                return f"{LUCK}. {say}"
    return verdict


def shadow_test(case: str) -> dict:
    """One case's shadow file against its known-good answers and its trap. Verdict words only."""
    import time
    solution = ROOT / ".gm" / f"{case}.sql"
    t0 = time.perf_counter()
    runs = list(shadow_runs(case, solution))
    took = time.perf_counter() - t0
    notes = [why for _, _, why in runs if why] + ([] if runs else ["no block"])
    alts = sorted((ROOT / ".gm" / "alt").glob(f"{case}.*.sql"))
    good = by_shadow = 0
    for alt in [solution] + alts:
        try:
            v = judge(case, alt)
        except duckdb.Error as e:
            v = f"did not run: {str(e)[:60]}"
        good += v == "CORRECT"
        by_shadow += v.startswith(LUCK)
        if v != "CORRECT":
            notes.append(f"{alt.name}: {v[:60]}")
        elif alt != solution and any(why for _, _, why in shadow_runs(case, alt)):
            notes.append(f"{alt.name}: does not run on a shadow, so it was not really tried there")
    trap = ROOT / ".gm" / f"{case}.trap.sql"
    try:
        tv = judge(case, trap) if trap.is_file() else "WRONG: none"
    except duckdb.Error:
        tv = "WRONG: did not run"
    if not tv.startswith("WRONG") or tv.startswith(LUCK):
        notes.append("trap file: " + tv[:60])
    if len(alts) < 3:
        notes.append(f"only {len(alts)} alternatives on file")
    return {"runs": len(runs), "took": took, "good": good, "alts": len(alts), "notes": notes, "by_shadow": by_shadow,
            "idle": shadow_idle(case)}


def selftest() -> int:
    """uv run check.py --shadows : every shadow builds, moves nothing it should not, and rejects no known-good answer.

    Prints verdict words only. Known-good answers are the reference and .gm/alt/NNN.*.sql (differently written,
    all correct); the trap file must stay wrong for its own reason, not by luck."""
    bad = 0
    for path in sorted((ROOT / ".gm").glob("[0-9][0-9][0-9].shadow.sql")):
        case = path.name[:3]
        t = shadow_test(case)
        notes = t["notes"] + (["slow"] if t["took"] > 2 else [])
        bad += bool(notes)
        print(f"{case}: {t['runs']} shadow{'s' if t['runs'] != 1 else ''}, {t['took']:.2f} s, "
              f"{t['good']} of {t['alts'] + 1} known-good answers CORRECT" + ("" if not notes else "  PROBLEM: " + "; ".join(notes))
              + ("" if not t["idle"] else "  note: " + "; ".join(t["idle"])))
    return bad


# ------------------------------------------------------------------ the data check
# Anyone may change or replace the records, so the game does not assume the ones its cases were written on.
# After each build every case is tried against the records that actually arrived:
#   withheld   the reference does not run, returns nothing, or the plain-Python recount (verify) disagrees
#              with it. Such a case cannot be judged fairly, so the game sets it aside (see play.py).
#   noted      the trap no longer bites, a shadow has a problem, or a shadow finds none of the rows it meant to
#              bend and so changes nothing. The case is still judged correctly; it has only lost some of its
#              teeth, so it stays playable.
# Drills, orientation steps and the lessons' worked examples (demos) are surveyed by drift.py. A demo that is not
# shown costs the lesson an illustration, not a drill: it is listed and never counted in the exit code. The result is cached beside the database, keyed to
# the build and to the files that define the cases and drills. Only categories are stored and printed.

WITHHOLD = ("reference does not run", "reference returns nothing", "recount does not run",
            "recount disagrees", "reference not judged correct")
_health = {}


def health_file() -> Path:
    return build_db.DB.with_suffix(".health.json")


def health_key() -> str:
    import hashlib
    h = hashlib.sha1()
    st = build_db.DB.stat()
    h.update(f"{st.st_size}:{st.st_mtime_ns}".encode())
    h.update(bytes(all((build_db.RAW / f"{n}.json").is_file() for n in build_db.DATASETS)))    # recounts need them
    files = sorted(p for p in (ROOT / ".gm").rglob("*") if p.is_file())
    files += [ROOT / n for n in ("lessons.py", "lessons_b.py", "lessons_c.py", "lessons_d.py", "adventure.py", "drift.py", "check.py")]
    for p in files:
        if p.is_file():
            h.update(p.name.encode() + b"\0" + p.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def verify_case(case: str) -> str:
    """Run .gm/NNN.verify.py and return '' if it prints match: True, else a category. Its output is never relayed."""
    import contextlib
    import gc
    import io
    import runpy
    path = ROOT / ".gm" / f"{case}.verify.py"
    if not path.is_file():
        return "recount does not run"
    out = io.StringIO()
    old_path = list(sys.path)
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            runpy.run_path(str(path), run_name="__main__")
    except BaseException:                     # noqa: a recount written for other records may fail in any way
        return "recount does not run"
    finally:
        sys.path[:] = old_path
        gc.collect()                          # the recount's own connection to the database goes with it
    last = (out.getvalue().strip().splitlines() or [""])[-1].strip()
    return "" if last == "match: True" else "recount disagrees"


def case_health(case: str, raw: bool = True) -> dict:
    """{"withheld": category} or {"notes": [categories]} for one case."""
    solution = ROOT / ".gm" / f"{case}.sql"
    con = leash(duckdb.connect(str(build_db.DB), read_only=True))
    try:
        rows = run(con, solution)
    except (duckdb.Error, OSError, IndexError):
        return {"withheld": WITHHOLD[0]}
    finally:
        con.close()
    if not rows:
        return {"withheld": WITHHOLD[1]}
    # the recount needs the raw files. A database whose raw files are gone (a copied folder, a merge that
    # removed them) is still the database: the case stands, and the report says it was not recounted
    bad = verify_case(case) if raw else ""
    if bad:
        return {"withheld": bad}
    try:
        if judge(case, solution) != "CORRECT":
            return {"withheld": WITHHOLD[4]}
    except duckdb.Error:
        return {"withheld": WITHHOLD[0]}
    notes = [] if raw else [NO_RAW]
    trap = ROOT / ".gm" / f"{case}.trap.sql"
    if trap.is_file():
        try:
            if judge(case, trap) == "CORRECT":
                notes.append("trap no longer bites")
        except duckdb.Error:
            notes.append("trap does not run")
    if shadow_blocks(case):
        t = shadow_test(case)
        if any(n.startswith("shadow does not build") for n in t["notes"]):
            notes.append("a shadow does not build")
        if t["by_shadow"]:
            notes.append(UNSOUND)
        if t["good"] + t["by_shadow"] < t["alts"] + 1:
            notes.append("two known-good answers disagree on these records")
        if any(n.startswith("trap file") for n in t["notes"]):
            notes.append("trap passes or fails by luck")
        notes += t["idle"]
    return {"notes": notes} if notes else {}


def health(force: bool = False, say=None) -> dict:
    """{"cases": {id: {...}}, "drills": {id: category}, "steps": {number: category}, "demos": {"lesson.position":
    category}} for today's records. "demos" may be missing from an older cache: read it with .get.
    Read from the cache beside the database when it is current, worked out (and cached) when it is not."""
    import json
    try:
        key = health_key()
    except OSError:
        return {"cases": {}, "drills": {}, "steps": {}}
    if not force and _health.get("key") == key:
        return _health
    path = health_file()
    if not force:
        try:
            cached = json.loads(path.read_text(encoding="utf-8"))
            if cached.get("key") == key and all(isinstance(cached.get(k), dict) for k in ("cases", "drills", "steps")):
                _health.clear()
                _health.update(cached)
                return _health
        except (OSError, ValueError, AttributeError):
            pass
    if say:
        say("Checking the cases and drills against the records ...")
    _health.clear()                               # so that the check itself tries every shadow
    raw = build_db.raw_complete()
    out = {"key": key, "cases": {}, "drills": {}, "steps": {}, "demos": {}}
    for meta in sorted((ROOT / ".gm").glob("[0-9][0-9][0-9].json")):
        case = meta.name[:3]
        if (ROOT / ".gm" / f"{case}.sql").is_file():
            found = case_health(case, raw)
            if found:
                out["cases"][case] = found
    try:
        import drift
        con = leash(duckdb.connect(str(build_db.DB), read_only=True))
        try:
            out["drills"], out["steps"] = drift.survey(con)
            out["demos"] = drift.demo_survey(con)
        finally:
            con.close()
    except duckdb.Error:
        pass
    try:
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(out, indent=1), encoding="utf-8")
        tmp.replace(path)
    except OSError:
        pass
    _health.clear()
    _health.update(out)
    return _health


def blunt(found: dict, case: str) -> bool:
    """True if the case is playable but its trap does not show on the records this machine holds."""
    return any(n in BLUNT for n in found["cases"].get(case, {}).get("notes", []))


def withheld(found: dict = None) -> dict:
    """{case id: category} for the cases today's records cannot support."""
    return {c: v["withheld"] for c, v in (found or health()).get("cases", {}).items() if v.get("withheld")}


def data_report(force: bool = False) -> int:
    """Print the data check. Returns the number of cases withheld plus drills and steps set aside."""
    h = health(force=force, say=print)
    cases = sorted(p.name[:3] for p in (ROOT / ".gm").glob("[0-9][0-9][0-9].json") if (ROOT / ".gm" / f"{p.name[:3]}.sql").is_file())
    held = {c: v["withheld"] for c, v in h["cases"].items() if v.get("withheld")}
    noted = {c: v["notes"] for c, v in h["cases"].items() if v.get("notes")}
    print(f"Cases: {len(cases) - len(held)} of {len(cases)} stand on today's records.")
    for c in sorted(held):
        print(f"  case {c}: WITHHELD ({held[c]})")
    for c in sorted(noted):
        print(f"  case {c}: playable, noted ({'; '.join(noted[c])})")
    try:
        import drift
        n_drills, n_steps = drift.totals()
    except Exception:                         # noqa: the report must not fail on the lessons
        n_drills = n_steps = 0
    print(f"Drills: {n_drills - len(h['drills'])} of {n_drills} in use.")
    for d in sorted(h["drills"]):
        print(f"  drill {d}: set aside ({h['drills'][d]})")
    print(f"Orientation steps: {n_steps - len(h['steps'])} of {n_steps} in use.")
    for st in sorted(h["steps"], key=lambda x: int(x)):
        print(f"  step {st}: passed over ({h['steps'][st]})")
    demos = h.get("demos") or {}
    try:
        n_demos = drift.demo_total()
    except Exception:                         # noqa: as above
        n_demos = 0
    lost = {k: v for k, v in demos.items() if "." in k}
    print(f"Worked examples: {n_demos - len(lost)} of {n_demos} shown.")
    for k in sorted(lost, key=lambda x: tuple(int(n) for n in x.split("."))):
        print(f"  lesson {k.split('.')[0]}, example {k.split('.')[1]}: not shown ({lost[k]})")
    for k in sorted((k for k in demos if "." not in k), key=int):
        print(f"  lesson {k}: {demos[k]}; the lesson says so and goes straight to its drills")
    if any(NO_RAW in v for v in noted.values()):
        print("The files in records/ are not all here, so no case was recounted from them. uv run make_records.py writes them again.")
    if not held and not noted and not h["drills"] and not h["steps"] and not demos:
        print("Everything stands.")
    return len(held) + len(h["drills"]) + len(h["steps"])


def main() -> None:
    if sys.argv[1:] == ["--shadows"]:
        sys.exit(1 if selftest() else 0)
    if sys.argv[1:] in (["--data"], ["--data", "--force"]):
        sys.stdout.reconfigure(encoding="utf-8")
        if not build_db.DB.is_file():
            sys.exit("There is no database yet. Start the game once, or run: uv run build_db.py")
        sys.exit(1 if data_report(force=True) else 0)
    if len(sys.argv) not in (2, 3):
        sys.exit("usage: uv run check.py 001 [path/to/query.sql]")
    case = sys.argv[1].zfill(3)
    answer = Path(sys.argv[2]) if len(sys.argv) == 3 else ROOT / "save" / "answers" / f"{case}.sql"
    if not answer.is_file():
        sys.exit(f"No answer yet: write your query in save/answers/{case}.sql")
    if not (ROOT / ".gm" / f"{case}.sql").is_file():
        sys.exit(f"Case {case} has no solution on file")
    try:
        health()                                  # judge as the game does on this machine's records
        print(f"Case {case}: {judge(case, answer)}")
    except duckdb.Error as e:
        sys.exit(f"Your query did not run: {e}")


if __name__ == "__main__":
    main()
