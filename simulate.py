"""SELECT * FROM BASEMENT: a gameplay simulator. Thousands of playthroughs, done by code.

    uv run simulate.py [--players N] [--seed S] [--out DIR] [--jobs J] [--cases K]
    uv run simulate.py --walk      one player who answers every drill with its own reference:
                                   says whether every lesson can still be completed on the records
                                   on this machine (anyone may make their own). Ids only.

Two instruments, no language model anywhere:

1. MUTATION PROBE (deterministic). The reference SQL of every query, blank and
   value drill is mutated the way a learner errs (dropped WHERE, flipped
   comparison, COUNT(*) for COUNT(column), ...). Every mutant is typed into the
   real game through Game.handle and the outcome is classified: accepted as
   correct, rejected with a targeted message, with a structural verdict, with a
   generic verdict, or a database error (explained specifically or by the
   fallback sentence). The same is done for each drill's documented `mistakes`,
   for a battery of plausible input forms, and for the cases. For a case the
   report keeps the kind, the class and, for every mutant that was accepted,
   one line naming the clause that was changed (never a whole query, never a
   result row). `--cases-only` runs just this part and writes cases_report.md.

2. LEARNER SIMULATION (Monte Carlo). Seeded players with skill, carelessness,
   persistence, patience and curiosity play from a fresh state through
   orientation and the Training Room, then try the first cases. The game is the
   real one; only the player is invented. See MODEL below for every assumption.

Nothing in the repo is written: progress lives in memory, answers and temp
files go to a private temp folder, the database is opened read-only, and the
script checks that save/ (and the old places: progress.json, PROGRESS.md,
.history, answers/) are byte-identical before and after. Output: report.md and report.json in --out
(default: a folder in the system temp directory).
"""
import argparse
import collections
import hashlib
import io
import json
import math
import os
import random
import re
import shutil
import sys
import tempfile
import threading
import time
import traceback
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PROTECTED = ["save", "progress.json", "PROGRESS.md", ".history", "answers"]   # the save folder, and where saves used to be
WATCHED = ["adventure.py", "play.py", "check.py", "lessons.py", "lessons_b.py", "lessons_c.py", "lessons_d.py", "regulars.py", "portraits.py", "world.py"]

# ----------------------------------------------------------------------------
# The invented learner. Everything here is an assumption, not a measurement.
# ----------------------------------------------------------------------------
MODEL = {
    # How much one event teaches (share of the remaining gap closed, times learn_rate).
    # THE key assumption: targeted feedback teaches about four times what a generic verdict does.
    "learn_weight": {"accepted": 1.0, "false_pass": 0.3, "targeted": 0.60, "structural": 0.35,
                     "generic": 0.15, "error_specific": 0.35, "error_fallback": 0.12,
                     "unknown_command": 0.0, "other": 0.1, "blocked": 0.1},
    # Added to the log-odds of the next attempt at the same drill.
    "retry_boost": {"targeted": 1.3, "structural": 0.7, "generic": 0.3, "error_specific": 0.9,
                    "error_fallback": 0.3, "unknown_command": 0.1, "other": 0.2, "blocked": 0.2},
    # Frustration added by one failed attempt; a hit removes `relief`.
    "frustration": {"targeted": 0.45, "structural": 0.7, "generic": 1.0, "error_specific": 0.6,
                    "error_fallback": 1.0, "unknown_command": 1.0, "other": 0.5, "blocked": 0.5},
    "relief": 1.5, "lesson_relief": 0.5, "retype_cost_per_100_chars": 0.25, "monotony": 0.15,
    "learn_rate": 0.25, "read_gain": 0.30, "decay_between_lessons": 0.03,
    "hint_boost": 1.0, "tip_boost": 0.6, "answer_shown_p": 0.97,
    "theta": {"const": 0.0, "skill": 3.0, "fluency": 2.0},
    # Difficulty proxy (log-odds), computed from the drill itself.
    "difficulty": {"choice": 0.0, "blank": 0.3, "fix": 0.7, "query": 1.0, "value": 1.3,
                   "per_char": 0.004, "per_clause": 0.15, "per_unshown_token": 0.5, "per_new_token": 0.2},
}
SETTINGS = {  # (mean, spread) of each trait; `baseline` is the headline run
    "baseline": {"ability": (0.50, 0.18), "careless": (0.05, 0.03), "patience": (9.0, 3.0),
                 "persistence": (2.0, 1.0), "curiosity": (0.12, 0.08), "confusion": 0.03},
    "rusty_impatient": {"ability": (0.32, 0.15), "careless": (0.09, 0.04), "patience": (6.0, 2.0),
                        "persistence": (1.4, 0.8), "curiosity": (0.08, 0.06), "confusion": 0.05},
    "fluent_patient": {"ability": (0.70, 0.15), "careless": (0.03, 0.02), "patience": (14.0, 4.0),
                       "persistence": (3.0, 1.2), "curiosity": (0.18, 0.10), "confusion": 0.015},
}
ANSI = re.compile(r"\x1b\[[0-9;]*m")
STRUCT = re.compile(r"rows, expected|columns?, expected|wrong order|too (many|few)", re.I)
MAX_MUT_PER_KIND = 3
ROW_CAP = 60000
SLOW_SECONDS = 12


# ----------------------------------------------------------------------------
# Harness: the real game, with its side effects cut off
# ----------------------------------------------------------------------------
class _Rows:
    def __init__(self, rows):
        self._rows = rows

    def fetchall(self):
        return self._rows

    def fetchone(self):
        return self._rows[0] if self._rows else None


class _Rel:
    """Stands in for a DuckDB relation: show() prints what the real one printed for the same arguments."""

    def __init__(self, con, sql):
        self._con, self._sql = con, sql

    @property
    def columns(self):
        """Column names, as the game's own table printer asks for them."""
        con = self._con
        cache = con.__dict__.setdefault("cols", {})
        if self._sql not in cache:
            cache[self._sql] = con._guard(lambda: list(con.real.sql(self._sql).columns), self._sql)
        r = cache[self._sql]
        if r[0] == "err":
            raise r[1][0](r[1][1])
        return r[1]

    def fetchall(self):
        return self._con.execute(self._sql).fetchall()

    def show(self, *a, **k):
        con, key = self._con, (self._sql, a, tuple(sorted(k.items())))
        r = con.shows.get(key)
        if r is None:
            def go():
                buf, old = io.StringIO(), sys.stdout
                sys.stdout = buf
                try:
                    con.real.sql(self._sql).show(*a, **k)
                finally:
                    sys.stdout = old
                return buf.getvalue()
            r = con.shows[key] = con._guard(go, self._sql)
        if r[0] == "err":
            raise r[1][0](r[1][1])
        sys.stdout.write(r[1])


class CachedCon:
    """A read-only connection whose results are remembered by SQL text. The game logic still runs."""

    def __init__(self, real, error):
        self.real, self.Error = real, error
        self.rows, self.shows, self.binds = {}, {}, {}
        self.slow, self.big = set(), set()

    def _guard(self, fn, sql):
        timer = threading.Timer(SLOW_SECONDS, self.real.interrupt)
        timer.start()
        t0 = time.perf_counter()
        try:
            return ("ok", fn())
        except self.Error as e:
            if time.perf_counter() - t0 >= SLOW_SECONDS - 0.5:
                self.slow.add(sql)
            return ("err", (type(e), str(e)))
        finally:
            timer.cancel()

    def execute(self, sql, *args):
        r = self.rows.get(sql)
        if r is None:
            r = self._guard(lambda: self.real.execute(sql).fetchall(), sql)
            if r[0] == "ok" and len(r[1]) > ROW_CAP:
                self.big.add(sql)
                r = ("ok", r[1][:ROW_CAP + 1])
            self.rows[sql] = r
        if r[0] == "err":
            raise r[1][0](r[1][1])
        return _Rows(r[1])

    def sql(self, sql):
        r = self.binds.get(sql)
        if r is None:
            r = self.binds[sql] = self._guard(lambda: self.real.sql(sql) is None, sql)
        if r[0] == "err":
            raise r[1][0](r[1][1])
        return None if r[1] else _Rel(self, sql)

    def close(self):
        pass


class Harness:
    def __init__(self, tmp):
        self.tmp = Path(tmp)
        self.tmp.mkdir(parents=True, exist_ok=True)
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        old, sys.stdout = sys.stdout, io.StringIO()   # the game decides TTY at import: make sure it is not one
        try:
            last = None
            for _ in range(40):                        # the game files may be mid-edit: wait and retry
                try:
                    import adventure
                    break
                except BaseException as e:             # noqa: a half-saved file can raise anything
                    last = e
                    for name in ("adventure", "lessons", "lessons_b", "lessons_c", "lessons_d", "regulars", "portraits", "world", "play", "check", "saves"):
                        sys.modules.pop(name, None)
                    time.sleep(1.5)
            else:
                raise RuntimeError(f"adventure.py would not import: {last!r}")
        finally:
            sys.stdout = old
        import duckdb
        import play
        import saves
        self.adv, self.play, self.duckdb = adventure, play, duckdb
        adventure.TTY = False
        adventure.ROOT = self.tmp
        saves.SAVE = self.tmp / "save"                 # answers/ and .history now live in the temp folder
        saves.migrate = saves.recover = lambda: None   # the real save is never moved, read or written from here
        saves.sync = lambda *a, **k: {"mode": "local", "url": None, "parked": [], "joined": False}
        tempfile.tempdir = str(self.tmp)
        play.save = lambda state, cases: None          # progress.json is never created
        play.sync = lambda *a, **k: []
        play.cmd_sync = lambda *a, **k: None
        cases = play.load_cases()
        play.load_cases = lambda: cases
        real_judge, memo = play.judge, {}

        def judge(case, answer):
            text = Path(answer).read_text(encoding="utf-8")
            k = (case, text)
            if k not in memo:
                try:
                    memo[k] = ("ok", real_judge(case, answer))
                except duckdb.Error as e:
                    memo[k] = ("err", (type(e), str(e)))
            if memo[k][0] == "err":
                raise memo[k][1][0](memo[k][1][1])
            return memo[k][1]
        play.judge = judge
        import build_db
        real = duckdb.connect(str(build_db.DB), read_only=True)
        try:                                           # one thread: a query without ORDER BY then returns rows in the
            real.execute("SET threads = 1")            # same order every run, which keeps the whole simulation repeatable
        except duckdb.Error:
            pass
        self.con = CachedCon(real, duckdb.Error)
        con = self.con

        class Shim:
            Error = duckdb.Error

            @staticmethod
            def connect(*a, **k):
                return con

            def __getattr__(self, name):
                return getattr(duckdb, name)
        adventure.duckdb = Shim()
        if hasattr(adventure, "settle_course"):
            adventure.settle_course()                  # LESSONS and DRILLS now hold only the drills that stand on these records
        self.LESSONS, self.DRILLS = adventure.LESSONS, adventure.DRILLS
        self.cases = cases
        self.fallback = adventure.Game.explain("zzz")
        self.columns = sorted({r[0] for r in con.execute(
            "select distinct column_name from information_schema.columns").fetchall()})
        self.tables = sorted(r[0] for r in con.execute("show tables").fetchall())
        self.games, self.memo = 0, {}

    def drill_id(self, li, di):
        return self.LESSONS[li]["drills"][di].get("id") or f"{li + 1}.{di + 1}"

    def new_game(self, seed):
        random.seed(seed)
        old, sys.stdout = sys.stdout, io.StringIO()
        try:
            g = self.adv.Game()

            def eof(text=""):
                raise EOFError
            g.ask = eof
            g.run()                                    # boots, builds self.commands, reads EOF, quits
        finally:
            sys.stdout = old
        ev = {}
        g._sim_ev, g._sim_cont = ev, []

        def ask(text=""):
            ev["asks"] = ev.get("asks", 0) + 1
            return g._sim_cont.pop(0) if g._sim_cont else ""
        g.ask = ask
        for word in ("sync", "save", "edit", "cls", "clear", "fast"):   # git, Notepad, os.system, sleeps
            if word in g.commands:
                g.commands[word] = (lambda w: lambda rest=None: ev.setdefault("blocked_cmd", w) and None)(word)

        # compare and diagnose are pure functions of (last query, drill): remember their verdicts
        memo, Error = self.memo, self.duckdb.Error
        real_compare, real_diagnose = getattr(g, "compare", None), getattr(g, "diagnose", None)
        if real_compare:
            def compare(want_sql, ordered=False, shape=None):
                k = ("c", g.last_sql, want_sql, bool(ordered), tuple(shape) if shape else None)
                r = memo.get(k)
                if r is None:
                    try:
                        r = ("ok", real_compare(want_sql, ordered, shape))
                    except Error as e:
                        r = ("err", (type(e), str(e)))
                    memo[k] = r
                if r[0] == "err":
                    raise r[1][0](r[1][1])
                return r[1]
            g.compare = compare
        if real_diagnose:
            def diagnose(d):
                k = ("d", g.last_sql, d.get("id") or id(d))
                if k not in memo:
                    memo[k] = real_diagnose(d)
                return memo[k]
            g.diagnose = diagnose

        def wrap(name, pre=None, post=None):
            orig = getattr(g, name, None)
            if orig is None:
                return

            def w(*a, **k):
                if pre:
                    pre(a, k)
                r = orig(*a, **k)
                if post:
                    post(a, k, r)
                return r
            setattr(g, name, w)
        wrap("train_hit", pre=lambda a, k: ev.__setitem__("hit", True))
        wrap("train_miss", pre=lambda a, k: ev.setdefault("miss", []).append(
            (a[1] if len(a) > 1 else k.get("detail")) or ""))
        wrap("diagnose", post=lambda a, k, r: ev.setdefault("diag", []).append(r))
        wrap("show", post=lambda a, k, r: ev.setdefault("show", []).append(bool(r)))
        wrap("explain", post=lambda a, k, r: ev.setdefault("explain", []).append(r))
        wrap("train_answer", post=lambda a, k, r: ev.__setitem__("answered", bool(r)))
        self.games += 1
        return g

    def send(self, g, line, cont=()):
        """Type one line. Returns (text printed, quit flag, crash or None)."""
        ev = g._sim_ev
        ev.clear()
        g._sim_cont = list(cont)
        buf, old = io.StringIO(), sys.stdout
        sys.stdout = buf
        crash, quit_now = None, False
        try:
            quit_now = bool(g.handle(line))
        except (Exception, SystemExit) as e:
            tb = traceback.extract_tb(e.__traceback__)
            where = [f"{Path(f.filename).name}:{f.lineno} {f.name}" for f in tb if "simulate.py" not in f.filename][-3:]
            crash = {"exc": type(e).__name__, "msg": str(e)[:160], "where": where}
        finally:
            sys.stdout = old
        return ANSI.sub("", buf.getvalue()), quit_now, crash

    def classify(self, out, ev):
        if ev.get("hit"):
            return "accepted"
        if ev.get("miss"):
            if any(ev.get("diag", [])):
                return "targeted"
            return "structural" if STRUCT.search(ev["miss"][-1]) else "generic"
        if ev.get("show") and not ev["show"][-1]:
            if "read-only" in out:
                return "blocked"
            if ev.get("explain"):
                return "error_fallback" if ev["explain"][-1] == self.fallback else "error_specific"
            return "error_fallback"
        if "did not run" in out:
            return "error_fallback"
        if "You don't know how to" in out:
            return "unknown_command"
        return "other"

    def goto(self, g, li, di):
        """Stand at one drill with a clean slate, by typing commands as a player would."""
        st = g.state
        st["drills"] = []
        for k in ("slips", "stars"):
            st.pop(k, None)
        st["items"] = []
        g.puzzle = None
        if getattr(g, "tut", None) is not None:
            self.send(g, "skip all")
        if getattr(g, "train", None) is None or getattr(g, "review", None):
            self.send(g, "train")
        self.send(g, f"lesson {li + 1}")
        for _ in range(di):
            self.send(g, "next")
        if g.train is None or self.DRILLS[g.train] != (li, di):
            g.train, g.train_wrong, g.last_sql = self.DRILLS.index((li, di)), 0, None
            return False
        return True


# ----------------------------------------------------------------------------
# Mutation engine: mechanical learner errors on a SQL string
# ----------------------------------------------------------------------------
def mask(s):
    """Same length; text inside single quotes replaced so keywords in literals are not seen."""
    out, i, n = [], 0, len(s)
    while i < n:
        if s[i] == "'":
            j = i + 1
            while j < n:
                if s[j] == "'":
                    if j + 1 < n and s[j + 1] == "'":
                        j += 2
                        continue
                    break
                j += 1
            out.append("'" + "\x01" * (min(j, n) - i - 1) + ("'" if j < n else ""))
            i = j + 1
        else:
            out.append(s[i])
            i += 1
    return "".join(out)[:n]


def close_paren(m, i):
    d = 0
    for j in range(i, len(m)):
        if m[j] == "(":
            d += 1
        elif m[j] == ")":
            d -= 1
            if d == 0:
                return j
    return -1


def enclosing_open(m, i):
    d = 0
    for j in range(i - 1, -1, -1):
        if m[j] == ")":
            d += 1
        elif m[j] == "(":
            if d == 0:
                return j
            d -= 1
    return -1


TERM = r"(?:GROUP\s+BY|HAVING|ORDER\s+BY|LIMIT|UNION|EXCEPT|INTERSECT|QUALIFY|WINDOW)\b"


def clause_end(m, i, term=TERM):
    """First position after i, at the same bracket depth, where a terminating keyword or a closing bracket sits."""
    rx, d, j = re.compile(term, re.I), 0, i
    while j < len(m):
        c = m[j]
        if c == "(":
            d += 1
        elif c == ")":
            if d == 0:
                return j
            d -= 1
        elif d == 0 and (c.isalpha()) and not (m[j - 1].isalnum() or m[j - 1] == "_") and rx.match(m, j):
            return j
        j += 1
    return len(m)


def split_top(m, a, b, sep):
    """Segments of m[a:b] split at depth-0 matches of sep. Returns ([(start, end)], [(sep_start, sep_end)])."""
    rx, d, j, start = re.compile(sep, re.I), 0, a, a
    segs, seps = [], []
    while j < b:
        c = m[j]
        if c == "(":
            d += 1
        elif c == ")":
            d -= 1
        elif d == 0:
            mt = rx.match(m, j)
            if mt and mt.end() <= b and (not c.isalpha() or not (m[j - 1].isalnum() or m[j - 1] == "_")):
                if c.isalpha() and mt.group(0).upper() == "AND" and re.search(
                        r"\bBETWEEN\b(?!.*\bAND\b)", m[start:j], re.I | re.S):
                    j += 1
                    continue
                segs.append((start, j))
                seps.append((j, mt.end()))
                start = j = mt.end()
                continue
        j += 1
    segs.append((start, b))
    return segs, seps


def calls(m, name):
    for mt in re.finditer(r"(?<![\w.])(?:%s)\s*\(" % name, m, re.I):
        o = mt.end() - 1
        c = close_paren(m, o)
        if c > 0:
            yield mt.start(), o, c


def _join(a, b):
    return (a.rstrip() + " " + b.lstrip()).strip()


def mutants(sql, ordered=False, columns=(), tables=()):
    """Yield (kind, mutated SQL). Kinds starting with typo_ are slips of the hand, the rest are slips of the mind."""
    s = sql.strip().rstrip(";").strip()
    m = mask(s)
    out = []

    def add(kind, text):
        text = text.strip()
        if text and text != s:
            out.append((kind, text))

    def sub(kind, pattern, repl, flags=re.I):
        for mt in re.finditer(pattern, m, flags):
            r = repl(mt) if callable(repl) else repl
            if r is not None:
                add(kind, s[:mt.start()] + r + s[mt.end():])

    # --- WHERE / HAVING and their conditions
    for kw, kind in (("WHERE", "where"), ("HAVING", "having")):
        for mt in re.finditer(r"\b%s\b" % kw, m, re.I):
            if kw == "WHERE" and m[:mt.start()].rstrip().endswith("("):
                continue                                   # FILTER (WHERE ...)
            end = clause_end(m, mt.end())
            add(f"{kind}_drop", _join(s[:mt.start()], s[end:]))
            segs, seps = split_top(m, mt.end(), end, r"AND\b|OR\b")
            if len(segs) >= 2:
                for k in range(len(segs)):
                    if k == 0:
                        add("cond_drop", s[:segs[0][0]] + " " + s[segs[1][0]:].lstrip())
                    else:
                        add("cond_drop", _join(s[:seps[k - 1][0]], s[segs[k][1]:]))
    if re.search(r"\bGROUP\s+BY\b", m, re.I):
        sub("where_as_having", r"\bWHERE\b", lambda mt: None if m[:mt.start()].rstrip().endswith("(") else "HAVING")
    sub("having_as_where", r"\bHAVING\b", "WHERE")
    for mt in re.finditer(r"\s*\bFILTER\s*\(", m, re.I):
        c = close_paren(m, mt.end() - 1)
        if c > 0:
            add("filter_drop", s[:mt.start()] + s[c + 1:])

    def between_and(mt):
        return bool(re.search(r"\bBETWEEN\b(?!.*\bAND\b)", m[max(0, mt.start() - 90):mt.start()], re.I | re.S))
    sub("and_to_or", r"\bAND\b", lambda mt: None if between_and(mt) else "OR")
    sub("or_to_and", r"\bOR\b", "AND")

    # --- comparisons
    for mt in re.finditer(r"(?<![<>=!|:\-])(>=|<=|<>|!=|>|<|=)(?![<>=])", m):
        op = mt.group(1)
        left = re.search(r"([\w.\"]+)\s*$", m[:mt.start()])
        right = re.match(r"\s*([\w.\"]+)", m[mt.end():])
        ident = lambda t: bool(t) and re.match(r"[A-Za-z_\"]", t.group(1)) and t.group(1).upper() not in ("TRUE", "FALSE", "NULL")
        two_columns = ident(left) and ident(right)
        for new, kind in {">": [(">=", "cmp_boundary"), ("<", "cmp_direction")], ">=": [(">", "cmp_boundary")],
                          "<": [("<=", "cmp_boundary"), (">", "cmp_direction")], "<=": [("<", "cmp_boundary")],
                          "=": [("<>", "eq_to_neq")], "<>": [("=", "neq_to_eq")], "!=": [("=", "neq_to_eq")]}[op]:
            if two_columns and kind in ("eq_to_neq", "cmp_direction"):
                continue                                   # a join key turned inside out: a cross join, not a slip
            add(kind, s[:mt.start()] + new + s[mt.end():])
    for mt in re.finditer(r"([<>=]\s*)(\d+)(?![\w.])", m):
        n = int(mt.group(2))
        add("number_magnitude" if n >= 10 else "number_off_by_one",
            s[:mt.start(2)] + str(n * 10 if n >= 10 else n + 1) + s[mt.end(2):])
    sub("between_exclusive", r"([\w.]+)\s+BETWEEN\s+(\S+)\s+AND\s+(\S+)",
        lambda mt: f"{s[mt.start(1):mt.end(1)]} > {s[mt.start(2):mt.end(2)]} AND {s[mt.start(1):mt.end(1)]} < {s[mt.start(3):mt.end(3)]}")

    # --- DISTINCT, COUNT, aggregates
    sub("distinct_drop", r"\bSELECT\s+DISTINCT\b", "SELECT")
    first = re.search(r"\bSELECT\s+(?!DISTINCT\b)", m, re.I)
    if first and not re.search(r"\bSELECT\s+DISTINCT\b|\b(?:COUNT|SUM|AVG|MIN|MAX|MEDIAN|BOOL_OR|BOOL_AND|STRING_AGG)\s*\(|\bGROUP\s+BY\b", m, re.I):
        add("distinct_add", s[:first.end()] + "DISTINCT " + s[first.end():])
    sub("count_distinct_to_col", r"\bCOUNT\s*\(\s*DISTINCT\s+", "COUNT(")
    sub("count_distinct_to_star", r"\bCOUNT\s*\(\s*DISTINCT\s+[\w.]+\s*\)", "COUNT(*)")
    sub("count_col_to_star", r"\bCOUNT\s*\(\s*(?!DISTINCT\b)[\w.]+\s*\)", "COUNT(*)")
    sub("count_col_to_distinct", r"\bCOUNT\s*\(\s*(?!DISTINCT\b)(?=[\w.]+\s*\))", "COUNT(DISTINCT ")
    colset = {c.lower() for c in columns}
    seen_cols = []
    for mt in re.finditer(r"(?<![\w.])((?:\w+\.)?(\w+))(?![\w(])", m):
        if mt.group(2).lower() in colset and s[mt.start(1):mt.end(1)] not in seen_cols:
            seen_cols.append(s[mt.start(1):mt.end(1)])
    for col in seen_cols[:2]:
        sub("count_star_to_col", r"\bCOUNT\s*\(\s*\*\s*\)", f"COUNT({col})")
    for a, b in (("SUM", "AVG"), ("AVG", "SUM"), ("MIN", "MAX"), ("MAX", "MIN"), ("SUM", "COUNT"), ("AVG", "MEDIAN"),
                 ("MEDIAN", "AVG"), ("LAG", "LEAD"), ("LEAD", "LAG")):
        sub(f"{'lag_lead' if a in ('LAG', 'LEAD') else 'agg'}_{a.lower()}_to_{b.lower()}", r"(?<![\w.])%s(?=\s*\()" % a, b)
    for a, others in (("RANK", ("ROW_NUMBER", "DENSE_RANK")), ("ROW_NUMBER", ("RANK",)), ("DENSE_RANK", ("RANK", "ROW_NUMBER"))):
        for b in others:
            sub(f"rank_{a.lower()}_to_{b.lower()}", r"(?<![\w.])%s(?=\s*\()" % a, b)

    # --- joins, UNION
    sub("join_left_to_inner", r"\bLEFT\s+(?:OUTER\s+)?JOIN\b", "JOIN")
    for mt in re.finditer(r"(?:\b(\w+)\s+)?\bJOIN\b", m, re.I):
        w = (mt.group(1) or "").upper()
        if w == "INNER":
            add("join_inner_to_left", s[:mt.start()] + "LEFT JOIN" + s[mt.end():])
        elif w not in ("LEFT", "RIGHT", "FULL", "CROSS", "OUTER", "SEMI", "ANTI", "NATURAL", "ASOF"):
            j = mt.end() - 4
            add("join_inner_to_left", s[:j] + "LEFT JOIN" + s[mt.end():])
    sub("union_all_to_union", r"\bUNION\s+ALL\b", "UNION")
    sub("union_to_union_all", r"\bUNION\b(?!\s+ALL\b)", "UNION ALL")

    # --- literals and NULL
    for mt in re.finditer(r"'((?:[^']|'')*)'", s):
        if m[mt.start()] != "'":
            continue
        text = mt.group(1)
        before = m[:mt.start()].rstrip().upper()
        case_blind = before.endswith("ILIKE") or bool(re.search(r"\b(?!IN\b)[A-Z_]\w*\s*\($", before))
        if re.search(r"[A-Za-z]", text):
            alt = text.lower() if text.lower() != text else text.upper()
            if not case_blind:                             # ILIKE and function keywords ('day') ignore case anyway
                add("literal_case", s[:mt.start(1)] + alt + s[mt.end(1):])
            if re.fullmatch(r"[A-Za-z_]\w*", text):
                add("typo_missing_quotes", s[:mt.start()] + text + s[mt.end():])
                add("typo_double_quotes", s[:mt.start()] + '"' + text + '"' + s[mt.end():])
            if text.startswith("%") and text.endswith("%") and len(text) > 2:
                add("like_wildcard", s[:mt.start(1)] + text[1:] + s[mt.end(1):])
    sub("null_eq", r"\bIS\s+NOT\s+NULL\b", "<> NULL")
    sub("null_eq", r"\bIS\s+NULL\b", "= NULL")
    sub("null_negate", r"\bIS\s+NOT\s+NULL\b", "IS NULL")
    sub("null_negate", r"\bIS\s+NULL\b", "IS NOT NULL")
    sub("like_to_eq", r"(?<!I)\bLIKE\b", "=")
    sub("ilike_to_like", r"\bILIKE\b", "LIKE")
    sub("in_negate", r"\bNOT\s+IN\b", "IN")
    sub("in_negate", r"(?<!NOT )\bIN(?=\s*\()", "NOT IN")
    sub("exists_negate", r"\bNOT\s+EXISTS\b", "EXISTS")
    sub("exists_negate", r"(?<!NOT )\bEXISTS\b", "NOT EXISTS")

    # --- functions wrapped around a value
    def args_of(o, c):
        segs, _ = split_top(m, o + 1, c, r",")
        return [s[a:b].strip() for a, b in segs]
    for name, kind in (("COALESCE|IFNULL", "coalesce_drop"), ("LOWER|UPPER|TRIM", "textfunc_drop"),
                       ("NULLIF", "nullif_drop"), ("SUBSTR|SUBSTRING", "substr_drop"), ("ABS", "abs_drop")):
        for a, o, c in calls(m, name):
            got = args_of(o, c)
            if got and got[0]:
                add(kind, s[:a] + got[0] + s[c + 1:])
    for a, o, c in calls(m, "SUBSTR|SUBSTRING"):
        got = args_of(o, c)
        if len(got) == 3 and got[2].isdigit():
            add("substr_length", s[:a] + f"SUBSTR({got[0]}, {got[1]}, {int(got[2]) + 1})" + s[c + 1:])
        if len(got) >= 2 and got[1] == "1":
            add("substr_zero_start", s[:a] + f"SUBSTR({', '.join([got[0], '0'] + got[2:])})" + s[c + 1:])
    for a, o, c in calls(m, "ROUND"):
        got = args_of(o, c)
        if got and got[0]:
            add("round_drop", s[:a] + got[0] + s[c + 1:])
            if len(got) == 2 and got[1].isdigit():
                n = int(got[1])
                add("round_digits", s[:a] + f"ROUND({got[0]}, {n + 1})" + s[c + 1:])
                if n >= 1:
                    add("round_digits", s[:a] + f"ROUND({got[0]}, {n - 1})" + s[c + 1:])
    for a, o, c in calls(m, "CAST|TRY_CAST"):
        segs, _ = split_top(m, o + 1, c, r"AS\b")
        if len(segs) == 2:
            add("cast_drop", s[:a] + s[segs[0][0]:segs[0][1]].strip() + s[c + 1:])
    sub("cast_drop", r"::\s*\w+", "")
    for a, o, c in calls(m, "DATE_DIFF|DATEDIFF|DATE_SUB"):
        got = args_of(o, c)
        if len(got) == 3:
            add("date_args_swap", s[:o + 1] + f"{got[0]}, {got[2]}, {got[1]}" + s[c:])
    sub("case_else_drop", r"\s+ELSE\s+(?:(?!\bEND\b|\bCASE\b|\bWHEN\b).)+?(?=\s+END\b)", "", re.I | re.S)
    sub("pct_scale_drop", r"\s*\*\s*100(?:\.0+)?(?![\w.])", "")
    sub("pct_scale_drop", r"(?<![\w.])100(?:\.0+)?\s*\*\s*", "")

    # --- window pieces
    for mt in re.finditer(r"\bPARTITION\s+BY\b", m, re.I):
        end = clause_end(m, mt.end(), r"(?:ORDER\s+BY|ROWS|RANGE)\b")
        add("partition_drop", _join(s[:mt.start()], s[end:]).replace("( ", "("))

    # --- ORDER BY and LIMIT
    for mt in re.finditer(r"\bORDER\s+BY\b", m, re.I):
        o = enclosing_open(m, mt.start())
        before = m[:o].rstrip().upper() if o >= 0 else ""
        in_window = o >= 0 and (before.endswith("OVER") or re.search(r"\w$", before) is not None and not before.endswith(("AS", "FROM", "IN", "EXISTS", "JOIN")))
        end = clause_end(m, mt.end(), r"(?:LIMIT|OFFSET|UNION|EXCEPT|INTERSECT|ROWS|RANGE|GROUPS)\b")
        segs, seps = split_top(m, mt.end(), end, r",")
        a0, b0 = segs[0]
        key = s[a0:b0]
        if re.search(r"\bDESC\b", m[a0:b0], re.I):
            flipped = re.sub(r"\s*\bDESC\b", "", key, flags=re.I)
        elif re.search(r"\bASC\b", m[a0:b0], re.I):
            flipped = re.sub(r"\bASC\b", "DESC", key, flags=re.I)
        else:
            flipped = key.rstrip() + " DESC" + (" " if key.endswith(" ") else "")
        if in_window:
            add("window_order_flip", s[:a0] + flipped + s[b0:])
            continue
        has_limit = bool(re.match(r"LIMIT\b", m[end:], re.I))
        if not (has_limit or (ordered and o < 0)):
            continue                                       # row order is not checked here: equivalent by construction
        add("order_flip", s[:a0] + flipped + s[b0:])
        add("order_drop", _join(s[:mt.start()], s[end:]))
        if len(segs) >= 2:
            add("order_key_drop", s[:seps[-1][0]] + (" " if end < len(s) else "") + s[end:])
            add("order_key_drop", s[:a0] + " " + s[segs[1][0]:].lstrip())
            add("order_key_swap", s[:a0] + " " + s[segs[1][0]:segs[1][1]].strip() + ", " + key.strip() + " " + s[segs[1][1]:].lstrip(" "))
    for mt in re.finditer(r"\s*\bLIMIT\s+(\d+)\b", m, re.I):
        n = int(mt.group(1))
        add("limit_drop", s[:mt.start()] + s[mt.end():])
        add("limit_number", s[:mt.start(1)] + str(n + 1) + s[mt.end(1):])
        if n > 1:
            add("limit_number", s[:mt.start(1)] + str(n - 1) + s[mt.end(1):])

    # --- GROUP BY
    for mt in re.finditer(r"\bGROUP\s+BY\b", m, re.I):
        end = clause_end(m, mt.end(), r"(?:HAVING|ORDER\s+BY|LIMIT|UNION|EXCEPT|INTERSECT|QUALIFY|WINDOW)\b")
        segs, seps = split_top(m, mt.end(), end, r",")
        add("group_drop", _join(s[:mt.start()], s[end:]))
        if len(segs) >= 2:
            for k in range(len(segs)):
                if k == 0:
                    add("group_col_drop", s[:segs[0][0]] + " " + s[segs[1][0]:].lstrip())
                else:
                    add("group_col_drop", _join(s[:seps[k - 1][0]], s[segs[k][1]:]))

    # --- the SELECT list (outermost first)
    selects = [mt for mt in re.finditer(r"\bSELECT\b(?:\s+DISTINCT\b)?", m, re.I)]
    depth_of = lambda i: m[:i].count("(") - m[:i].count(")")
    selects.sort(key=lambda mt: (depth_of(mt.start()), -mt.start()))
    for mt in selects[:3]:
        end = clause_end(m, mt.end(), r"FROM\b")
        has_from = bool(re.match(r"FROM\b", m[end:], re.I))
        segs, seps = split_top(m, mt.end(), end, r",")
        items = [s[a:b].strip() for a, b in segs]
        outer = depth_of(mt.start()) == 0
        if len(items) >= 2:
            for k in range(len(items)):
                add("col_drop", s[:mt.end()] + " " + ", ".join(items[:k] + items[k + 1:]) + " " + s[end:])
        if len(items) >= 2 and outer:
            add("col_swap", s[:mt.end()] + " " + ", ".join([items[1], items[0]] + items[2:]) + " " + s[end:])
            if len(items) >= 3:
                add("col_swap", s[:mt.end()] + " " + ", ".join(items[:-2] + [items[-1], items[-2]]) + " " + s[end:])
        if len(items) >= 2:
            add("typo_missing_comma", s[:seps[0][0]] + " " + s[seps[0][1]:].lstrip())
        if outer and has_from and items != ["*"] and "(" not in "".join(items):
            add("col_star", s[:mt.end()] + " * " + s[end:])

    # --- slips of the hand
    lit = re.search(r"'(?:[^']|'')*'", s)
    if lit:
        add("typo_missing_quote", s[:lit.end() - 1] + s[lit.end():])
    for word, bad in (("SELECT", "SELCT"), ("FROM", "FORM"), ("WHERE", "WHRE"), ("GROUP BY", "GROUP"),
                      ("ORDER BY", "ORDER"), ("HAVING", "HAVNG"), ("JOIN", "JION")):
        mt = re.search(r"\b%s\b" % word.replace(" ", r"\s+"), m, re.I)
        if mt:
            add("typo_keyword", s[:mt.start()] + bad + s[mt.end():])
    mt = re.search(r"\b(?:FROM|JOIN)\s+(\w+)", m, re.I)
    if mt and mt.group(1).lower() in {t.lower() for t in tables}:
        name = mt.group(1)
        add("typo_table", s[:mt.start(1)] + (name[:-1] if name.endswith("s") else name + "s") + s[mt.end(1):])
    for mt in re.finditer(r"(?<![\w.])(?:\w+\.)?(\w+)(?![\w(])", m):
        if mt.group(1).lower() in colset and len(mt.group(1)) > 3:
            add("typo_column", s[:mt.end(1) - 1] + s[mt.end(1):])
            break
    if ")" in m:
        k = m.rindex(")")
        add("typo_paren", s[:k] + s[k + 1:])

    def unsorted(q):
        """The query without a final ORDER BY that nothing checks."""
        mq = mask(q)
        last = None
        for mt in re.finditer(r"\bORDER\s+BY\b", mq, re.I):
            if mq[:mt.start()].count("(") == mq[:mt.start()].count(")"):
                last = mt
        if last is None or re.search(r"\b(LIMIT|OFFSET)\b", mq[last.end():], re.I):
            return q
        return q[:last.start()].rstrip()
    plain = None if ordered else unsorted(s)
    seen, per_kind, result = {s}, collections.Counter(), []
    for kind, text in out:
        if plain is not None and unsorted(text) == plain:
            continue                                       # differs only in a sort nobody checks: equivalent
        if text in seen or per_kind[kind] >= MAX_MUT_PER_KIND:
            continue
        seen.add(text)
        per_kind[kind] += 1
        result.append((kind, text))
    return result


TOPIC = [  # mutation kind prefix -> what the lesson must be about for the miss to matter most
    ("where", r"WHERE"), ("cond", r"\bAND\b|\bOR\b"), ("and_to", r"\bAND\b|\bOR\b"), ("or_to", r"\bAND\b|\bOR\b"),
    ("cmp", r"[<>]"), ("eq_", r"<>|!="), ("neq", r"<>|!="), ("number", r"[<>]"), ("between", r"BETWEEN"),
    ("distinct", r"DISTINCT"), ("count_star", r"NULL|COUNT\(\s*[A-Z]"), ("count", r"COUNT"), ("join_inner", r"LEFT JOIN"), ("join_left", r"LEFT JOIN"), ("agg", r"SUM|AVG|MIN|MAX"), ("lag", r"LAG|LEAD"),
    ("rank", r"RANK|ROW_NUMBER"), ("join", r"JOIN"), ("union", r"UNION"), ("literal", r"'"), ("like", r"LIKE"),
    ("ilike", r"LIKE"), ("null", r"NULL"), ("in_", r"\bIN\b"), ("exists", r"EXISTS"), ("coalesce", r"COALESCE"),
    ("textfunc", r"LOWER|UPPER|TRIM"), ("nullif", r"NULLIF"), ("substr", r"SUBSTR"), ("round", r"ROUND"),
    ("cast", r"CAST"), ("date", r"DATE"), ("case", r"CASE"), ("pct", r"100"), ("partition", r"PARTITION"),
    ("window", r"OVER"), ("order", r"ORDER BY"), ("limit", r"LIMIT"), ("group", r"GROUP BY"),
    ("having", r"HAVING"), ("filter", r"FILTER"),
]
CONFUSE = {
    "FROM": ["IN", "WHERE", "OF"], "WHERE": ["HAVING", "AND", "WHEN"], "HAVING": ["WHERE", "AND"],
    "ON": ["WHERE", "AND", "USING"], "DESC": ["ASC", "DESCENDING", "DOWN"], "ASC": ["DESC"],
    "MAX": ["MIN", "SUM", "COUNT", "TOP"], "MIN": ["MAX", "COUNT"], "SUM": ["AVG", "COUNT", "TOTAL"],
    "AVG": ["SUM", "MEAN", "MEDIAN"], "COUNT": ["SUM", "NUMBER"], "DISTINCT": ["UNIQUE", "ALL", "DIFFERENT"],
    "AND": ["OR"], "OR": ["AND"], "LEFT": ["INNER", "RIGHT"], "LEFT JOIN": ["JOIN", "RIGHT JOIN"],
    "UNION": ["UNION ALL", "JOIN", "AND"], "UNION ALL": ["UNION"], "IS NULL": ["= NULL", "IS NOT NULL"],
    "IS NOT NULL": ["<> NULL", "IS NULL"], "GROUP BY": ["ORDER BY", "GROUP"], "ORDER BY": ["GROUP BY", "SORT BY"],
    "LIMIT": ["TOP", "FIRST"], "AS": ["=", "IS"], "OVER": ["GROUP BY", "PARTITION"], "PARTITION BY": ["GROUP BY", "ORDER BY"],
    "WITH": ["SELECT", "AS"], "CASE": ["IF", "WHEN"], "WHEN": ["IF", "WHERE"], "THEN": ["=", "AS"], "ELSE": ["OR", "END"],
    "COALESCE": ["IFNULL", "ISNULL", "NULLIF"], "ROUND": ["TRUNC", "FLOOR"], "CAST": ["CONVERT", "AS"],
    "IN": ["=", "LIKE"], "LIKE": ["=", "IN"], "NOT": ["NO", "!"], "EXISTS": ["IN"], "NULL": ["0", "''"],
}


# Mutations that are usually NOT mistakes on this schema: a different but equally right way to write the query
# (DISTINCT on rows that are already unique, COUNT(key) for COUNT(*), LEFT JOIN where every row has a match,
# RANK for ROW_NUMBER when the sort has a unique tie-break, UNION for UNION ALL on rows that cannot repeat).
# An accepted mutant of these kinds is reported as an alternative, not as a weak drill.
ALTERNATIVE = {"distinct_add", "count_star_to_col", "count_col_to_distinct", "join_inner_to_left",
               "rank_row_number_to_rank", "rank_rank_to_row_number", "rank_rank_to_dense_rank", "rank_dense_rank_to_rank",
               "rank_dense_rank_to_row_number", "union_all_to_union", "substr_drop", "cast_drop", "confused_word",
               "limit_drop", "limit_number", "col_star", "col_drop", "col_swap"}


def bucket(kind):
    """Why a wrong-looking answer was accepted: a valid alternative, row-order luck, or data that cannot tell."""
    if kind in ALTERNATIVE:
        return "alternative"
    return "order_luck" if kind.startswith("order_") else "data"


def on_topic(kind, lesson):
    text = (lesson.get("title", "") + " " + lesson.get("pattern", "")).upper()
    for prefix, rx in TOPIC:
        if kind.startswith(prefix):
            return bool(re.search(rx, text))
    return False


def fmt_value(v):
    """A value as a player would read it off the screen and type it."""
    if v is None:
        return None
    if isinstance(v, bool):
        return str(v).lower()
    if isinstance(v, int):
        return str(v)
    try:
        f = float(v)
        if isinstance(v, str):
            return v
        return str(int(f)) if f == int(f) else ("%.6f" % f).rstrip("0").rstrip(".")
    except (TypeError, ValueError):
        return str(v)


def one_line(sql):
    return " ".join(sql.strip().rstrip(";").split())


def kind_of(d):
    k = d.get("kind", "query")
    return "fix" if k == "query" and d.get("broken") else k


WORDS = set("""SELECT FROM WHERE AND OR NOT IN LIKE ILIKE BETWEEN IS NULL DISTINCT ORDER BY ASC DESC LIMIT GROUP HAVING
JOIN LEFT RIGHT FULL INNER ON USING AS CASE WHEN THEN ELSE END WITH OVER PARTITION UNION ALL EXISTS EXCEPT INTERSECT
FILTER ROWS RANGE PRECEDING FOLLOWING UNBOUNDED CURRENT RECURSIVE QUALIFY INTERVAL OFFSET NULLS TRUE FALSE""".split())


def sql_tokens(sql):
    m = mask(sql or "")
    toks = {w.upper() for w in re.findall(r"[A-Za-z_]+", m) if w.upper() in WORDS}
    toks |= {w.upper() for w in re.findall(r"([A-Za-z_]\w*)\s*\(", m) if w.upper() not in ("IN", "AS", "ON", "AND", "OR", "FROM", "BY", "USING", "OVER", "FILTER", "EXISTS", "WHERE", "SELECT", "NOT", "THEN", "ELSE", "WHEN", "ALL")}
    return toks - {"BY", "AS", "END", "THEN", "ALL"}


def prose_tokens(text):
    return {w for w in re.findall(r"\b[A-Z_]{2,}\b", text or "")}


def static_info(H):
    """What can be read off the lessons themselves: typing load, difficulty proxy, kind runs, unshown words."""
    info, shown = {}, set()
    for li, lesson in enumerate(H.LESSONS):
        card = prose_tokens(lesson.get("say", "")) | sql_tokens(lesson.get("pattern", "")) | prose_tokens(lesson.get("pattern", ""))
        for demo in lesson.get("demo", []):
            card |= sql_tokens(demo.get("sql", "")) | prose_tokens(demo.get("note", ""))
        before_lesson = set(shown)
        shown |= card
        for di, d in enumerate(lesson["drills"]):
            did, kind = H.drill_id(li, di), kind_of(d)
            sql = one_line(d.get("sql", "")) if d.get("sql") else ""
            answer = None
            if kind == "choice":
                lines = ["ABC"[d.get("answer", 0)]]
                need = set()
            elif kind == "blank":
                lines = [d.get("fill", "")]
                need = sql_tokens(d.get("fill", "")) | ({d.get("fill", "").upper()} & WORDS)
            elif kind == "value":
                try:
                    answer = fmt_value(H.con.execute(d["sql"]).fetchall()[0][0])
                except Exception:
                    answer = None
                lines = [sql + ";", answer or "?"]
                need = sql_tokens(sql)
            else:
                lines = [sql + ";", "submit"]
                need = sql_tokens(sql)
            visible = prose_tokens(d.get("do", "")) | prose_tokens(d.get("tip", "")) | sql_tokens(d.get("template", "")) \
                | sql_tokens((d.get("broken") or {}).get("sql", "")) | prose_tokens((d.get("broken") or {}).get("note", ""))
            unshown = sorted(need - shown)
            new = sorted((need & shown) - before_lesson)
            clauses = len(re.findall(r"\b(WHERE|GROUP\s+BY|HAVING|ORDER\s+BY|LIMIT|JOIN|UNION|OVER|WITH|CASE|SELECT)\b", mask(sql), re.I)) if kind != "choice" else 0
            typing = sum(len(x) + 1 for x in lines)
            D = MODEL["difficulty"]
            chars = len(d.get("fill", "")) * 5 if kind == "blank" else (len(sql) if kind in ("query", "fix", "value") else 0)
            diff = D[kind] + D["per_char"] * chars + D["per_clause"] * max(0, clauses - 1) \
                + D["per_unshown_token"] * len(unshown) + D["per_new_token"] * len(new)
            info[did] = {"id": did, "lesson": li + 1, "pos": di + 1, "kind": kind, "lines": lines, "answer": answer,
                         "typing": typing, "clauses": clauses, "unshown": unshown,
                         "unshown_not_even_in_drill_text": sorted(set(unshown) - visible), "new": new,
                         "difficulty": round(diff, 3), "ordered": bool(d.get("ordered")), "n_mistakes": len(d.get("mistakes", []))}
            shown |= need | sql_tokens(d.get("show", "")) | sql_tokens(d.get("template", ""))
    return info


# ----------------------------------------------------------------------------
# Instrument 1: the mutation probe
# ----------------------------------------------------------------------------
def collapse(text):
    return " ".join(text.split())


def probe_drill(H, g, li, di, S):
    lesson = H.LESSONS[li]
    d = lesson["drills"][di]
    kind = d.get("kind", "query")
    res = {"mutants": [], "mistakes": [], "forms": [], "reference": None, "lock_insensitive": [], "skipped": 0, "broken": None}
    con = H.con

    def run_lines(lines, cont=()):
        """Type the lines at this drill from a clean slate. Returns (class, last output, event snapshot)."""
        here = getattr(g, "train", None) is not None and H.DRILLS[g.train] == (li, di) and not g.state.get("drills")
        if here and hasattr(g, "train_wrong") and hasattr(g, "last_sql") and not getattr(g, "puzzle", None):
            g.train_wrong, g.last_sql = 0, None            # nothing moved since the last input: wipe the slate in place
            g.state.pop("slips", None)
        else:
            H.goto(g, li, di)
        slips0 = sum(g.state.get("slips", {}).values())
        cls, out, crash = "other", "", None
        for n, line in enumerate(lines):
            out, _, crash = H.send(g, line, cont if n == 0 else ())
            if crash:
                return "crash", out, crash
            cls = H.classify(out, g._sim_ev)
            if cls == "accepted" or (cls.startswith("error") or cls in ("unknown_command", "blocked")) and n < len(lines) - 1:
                break
        slipped = sum(g.state.get("slips", {}).values()) > slips0
        err = re.search(r"[A-Za-z ]*Error:[^\n]*", out)
        return cls, out, {"slipped": slipped, "explain": (g._sim_ev.get("explain") or [None])[-1], "error": err.group(0).strip()[:110] if err else None,
                          "said": next((x for x in g._sim_ev.get("diag", []) if x), None)}

    def safe(sql):
        """False if the query is too slow or too large to be a fair thing to type."""
        try:
            con.execute(sql.rstrip(";"))
        except Exception:
            pass
        return sql.rstrip(";") not in con.slow and sql.rstrip(";") not in con.big

    extra_out = [""]

    def record(kindname, lines, cls, extra):
        row = {"kind": kindname, "input": lines[0] if len(lines) <= 2 else lines, "class": cls,
               "typo": kindname.startswith("typo_"), "on_topic": on_topic(kindname, lesson)}
        if cls == "crash":
            row["crash"] = extra
        elif isinstance(extra, dict) and cls.startswith("error"):
            row["explain"], row["error"] = extra.get("explain"), extra.get("error")
        elif cls == "unknown_command":
            row["says"] = collapse(extra_out[0])[:70]
        res["mutants"].append(row)

    # the drill's own reference must pass
    cls, out, extra = run_lines(S["lines"])
    res["reference"] = cls

    # a query quoted in the drill's tip: does it run, and does the screen show all of what it returns?
    tip = re.search(r"\b(?:SELECT|WITH)\b[^;]*;", d.get("tip") or "")
    if tip:
        H.goto(g, li, di)
        out, _, crash = H.send(g, tip.group(0))
        cut = re.search(r"(\d+) rows \((\d+) shown\)", out)
        res["tip_query"] = {"sql": tip.group(0), "class": "crash" if crash else H.classify(out, g._sim_ev),
                            "rows": int(cut.group(1)) if cut else None, "rows_shown": int(cut.group(2)) if cut else None,
                            "answer_on_screen": (S["answer"] in out) if kind == "value" and S.get("answer") else None}

    if kind == "query":
        for mk, msql in mutants(d["sql"], d.get("ordered", False), H.columns, H.tables):
            if not safe(msql):
                res["skipped"] += 1
                continue
            lines = [one_line(msql) + ";", "submit"]
            cls, out, extra = run_lines(lines)
            extra_out[0] = out
            record(mk, lines, cls, extra)
        for n, mis in enumerate(d.get("mistakes", [])):
            cls, out, extra = run_lines([one_line(mis["sql"]) + ";", "submit"])
            said = extra.get("said") if isinstance(extra, dict) else None
            if cls == "targeted" and said and collapse(said) == collapse(mis.get("say", "")):
                state = "reached"
            elif cls == "targeted":
                state = "shadowed_by_another_entry"
            elif cls == "accepted":
                state = "accepted_as_correct"
            elif cls.startswith("error"):
                state = "never_shown_query_errors"
            else:
                state = "not_matched_" + cls
            res["mistakes"].append({"n": n + 1, "state": state, "sql": mis["sql"]})
        if d.get("broken"):
            cls, out, extra = run_lines([one_line(d["broken"]["sql"]) + ";", "submit"])
            res["broken"] = cls
        low = re.sub(r"'[^']*'|[^']+", lambda t: t.group(0) if t.group(0).startswith("'") else t.group(0).lower(), one_line(d["sql"]))
        q = one_line(d["sql"])
        cut = q.upper().find(" FROM ")
        forms = [("lowercase_sql", [low + ";", "submit"], ()), ("no_semicolon_then_enter", [q, "submit"], ()),
                 ("submit_before_running", ["submit"], ()), ("check_alias", [q + ";", "check"], ()),
                 ("run_instead_of_submit", [q + ";", "run"], ()), ("letter_A", ["A"], ()),
                 ("sql_then_error_then_submit", [q + ";", "SELECT nonsense FROM nowhere;", "submit"], ())]
        if cut > 0:
            forms.append(("two_lines", [q[:cut], "submit"], (q[cut + 1:] + ";",)))
        for name, lines, cont in forms:
            if name == "sql_then_error_then_submit":
                H.goto(g, li, di)
                H.send(g, lines[0])
                H.send(g, lines[1])
                out, _, crash = H.send(g, lines[2])
                cls = "crash" if crash else H.classify(out, g._sim_ev)
            else:
                cls, out, extra = run_lines(lines, cont)
            res["forms"].append({"form": name, "class": cls, "says": collapse(out)[:90] if cls in ("other", "unknown_command") else ""})

    elif kind == "blank":
        fill, template = d.get("fill", ""), d.get("template", "")
        cands = []
        if template.count("____") == 1 and fill:
            pre, suf = template.split("____")
            full = template.replace("____", fill)
            try:
                for mk, msql in mutants(full, d.get("ordered", False), H.columns, H.tables):
                    for p, sfx in ((pre, suf), (pre.strip(), suf.strip().rstrip(";").strip())):
                        if msql.startswith(p) and msql.endswith(sfx) and len(msql) >= len(p) + len(sfx):
                            piece = msql[len(p):len(msql) - len(sfx)].strip() if sfx else msql[len(p):].strip()
                            if piece and piece.lower() != fill.lower():
                                cands.append((mk, piece))
                            break
            except Exception:
                pass
            try:
                for mk, piece in mutants(fill, False, H.columns, H.tables):
                    cands.append((mk, piece))
            except Exception:
                pass
        for alt in CONFUSE.get(fill.upper().strip(), []):
            cands.append(("confused_word", alt))
        for other in lesson["drills"]:
            if other is not d and other.get("kind") == "blank" and other.get("fill") and other["fill"].lower() != fill.lower():
                cands.append(("other_fill", other["fill"]))
        if fill and len(fill) > 3:
            cands.append(("typo_fill", fill[:-1]))
        seen = set()
        for mk, piece in cands:
            if piece.lower() in seen or "\n" in piece:
                continue
            seen.add(piece.lower())
            if not safe(template.replace("____", piece)):
                res["skipped"] += 1
                continue
            cls, out, extra = run_lines([piece])
            extra_out[0] = out
            record(mk, [piece], cls, extra)
        full = one_line(template.replace("____", fill))
        for name, lines in (("fill_lowercase", [fill.lower()]), ("fill_with_semicolon", [fill + ";"]),
                            ("fill_in_quotes", ['"' + fill + '"']), ("fill_prefixed_FILL", ["fill " + fill]),
                            ("whole_query", [full + ";"]), ("whole_query_then_submit", [full + ";", "submit"]),
                            ("submit", ["submit"])):
            cls, out, extra = run_lines(lines)
            res["forms"].append({"form": name, "class": cls, "says": collapse(out)[:90] if cls in ("other", "unknown_command") else "",
                                 "slip": bool(isinstance(extra, dict) and extra.get("slipped"))})

    elif kind == "value":
        want = S.get("answer")
        wrong = []
        try:
            true_raw = con.execute(d["sql"]).fetchall()[0][0]
        except Exception:
            true_raw = None
        for mk, msql in mutants(d["sql"], True, H.columns, H.tables):
            if mk.startswith("typo_") or not safe(msql):
                continue
            try:
                rows = con.execute(msql).fetchall()
            except Exception:
                continue
            if not rows or not rows[0]:
                continue
            val = fmt_value(rows[0][0])
            if val is None:
                continue
            if val == want:
                res["lock_insensitive"].append({"kind": mk, "on_topic": on_topic(mk, lesson)})
                continue
            wrong.append((mk, val, one_line(msql)))
        tail = re.search(r"\bORDER\s+BY\b(?:(?!\bORDER\s+BY\b).)*\bLIMIT\s+1\s*$", mask(one_line(d["sql"])), re.I | re.S)
        if tail:                                           # top-of-the-list locks: is first place shared?
            q = one_line(d["sql"])
            cut = q.upper().rindex("LIMIT")
            try:
                ends = {fmt_value(con.execute(q[:cut] + ", 1 " + way + " LIMIT 1").fetchall()[0][0]) for way in ("ASC", "DESC")}
                res["lock_tie"] = sorted(str(x) for x in ends) if len(ends) > 1 else []
            except Exception:
                res["lock_tie"] = None
        if isinstance(true_raw, (int, float)) and not isinstance(true_raw, bool):
            f = float(true_raw)
            wrong += [("near_plus_one", fmt_value(f + 1), None), ("near_minus_one", fmt_value(f - 1), None)]
            if f != int(f):
                wrong.append(("near_truncated", str(int(f)), None))
        elif isinstance(want, str) and len(want) > 3:
            wrong.append(("near_misspelt", want[:-1], None))
        seen = set()
        for mk, val, msql in wrong:
            if val in seen or val == want:
                continue
            seen.add(val)
            cls, out, extra = run_lines([val])
            row = {"kind": mk, "input": val, "class": cls, "typo": False, "on_topic": on_topic(mk, lesson)}
            if msql:
                row["via"] = msql
            res["mutants"].append(row)
        if want is not None:
            q = one_line(d["sql"])
            forms = [("plain", [want]), ("in_quotes", ["'" + want + "'"]), ("trailing_full_stop", [want + "."]),
                     ("sentence_the_answer_is", ["the answer is " + want]), ("code_prefix", ["code " + want]),
                     ("equals_prefix", ["= " + want]), ("with_a_unit_word", [want + " ventures"]),
                     ("answer_prefix", ["answer " + want]), ("query_then_submit", [q + ";", "submit"]),
                     ("lowercase", [want.lower()]), ("uppercase", [want.upper()])]
            if isinstance(true_raw, (int, float)) and not isinstance(true_raw, bool):
                f = float(true_raw)
                if abs(f) >= 1000:
                    forms.append(("thousands_commas", [f"{f:,.0f}" if f == int(f) else f"{f:,}"]))
                if f == int(f):
                    forms.append(("with_point_zero", [f"{int(f)}.0"]))
                else:
                    forms += [("rounded_2dp", [f"{f:.2f}"]), ("rounded_1dp", [f"{f:.1f}"]), ("rounded_whole", [f"{f:.0f}"])]
                if 0 < abs(f) <= 100:
                    forms.append(("percent_sign", [want + "%"]))
            for name, lines in forms:
                cls, out, extra = run_lines(lines)
                res["forms"].append({"form": name, "class": cls, "says": collapse(out)[:90] if cls in ("other", "unknown_command") else "",
                                     "slip": bool(isinstance(extra, dict) and extra.get("slipped"))})

    elif kind == "choice":
        right = "ABC"[d.get("answer", 0)]
        opts = d.get("options", [])
        for k, letter in enumerate("ABC"[:len(opts)]):
            if letter != right:
                cls, out, extra = run_lines([letter])
                res["mutants"].append({"kind": "wrong_option", "input": letter, "class": cls, "typo": False, "on_topic": True})
        forms = [("lowercase_letter", [right.lower()]), ("letter_bracket", [right + ")"]), ("letter_in_brackets", ["(" + right + ")"]),
                 ("letter_full_stop", [right + "."]), ("letter_semicolon", [right + ";"]),
                 ("option_number", [str(d.get("answer", 0) + 1)]), ("option_text", [opts[d.get("answer", 0)]] if opts else ["?"]),
                 ("option_LETTER", ["option " + right]), ("answer_LETTER", ["answer " + right]), ("submit", ["submit"])]
        if d.get("show"):
            forms.append(("runs_the_shown_query", [one_line(d["show"]) + ";", right]))
        for name, lines in forms:
            cls, out, extra = run_lines(lines)
            res["forms"].append({"form": name, "class": cls, "says": collapse(out)[:90] if cls in ("other", "unknown_command") else "",
                                 "slip": bool(isinstance(extra, dict) and extra.get("slipped"))})
    return res


_TOKEN = re.compile(r"'(?:[^']|'')*'|\"[^\"]*\"|[A-Za-z_][\w.]*|\d+(?:\.\d+)?|<>|!=|>=|<=|::|\|\||\S")
_CLAUSES = {"SELECT", "FROM", "JOIN", "ON", "WHERE", "GROUP", "HAVING", "ORDER", "LIMIT", "OVER", "PARTITION",
            "WITH", "UNION", "CASE", "WHEN", "FILTER", "QUALIFY", "USING", "EXCEPT", "INTERSECT"}
_GLUE = re.compile(r" (?=[,)])|(?<=\() | (?=\()(?<=[A-Za-z_] )(?<!\b(?:AS|IN|ON|BY|OR) )(?<!\b(?:AND|NOT) )(?<!\b(?:FROM|JOIN|OVER|WHEN|THEN|ELSE) )(?<!\bWHERE )")


def describe_change(ref, mut, width=70):
    """One line on what a mutant changed: the fragment dropped, added or swapped and the clause it sits in.
    A fragment of the query at most; never a whole query and never a value read from the data."""
    a, b = _TOKEN.findall(ref), _TOKEN.findall(mut)
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[-1 - j] == b[-1 - j]:
        j += 1
    while j and sum(t == "(" for t in a[i:len(a) - j]) > sum(t == ")" for t in a[i:len(a) - j]):
        j -= 1                                             # keep the brackets of the fragment paired

    def frag(tokens):
        text = _GLUE.sub("", " ".join(tokens)).replace(" . ", ".").replace(" :: ", "::")
        return text if len(text) <= width else text[:width - 3].rstrip() + "..."
    gone, new = a[i:len(a) - j], b[i:len(b) - j]
    stack, cases, opener = [""], [], ""                    # the clause in force at each bracket depth
    for t in a[:i]:
        u = t.upper()
        if t == "(":
            stack.append(opener)
            opener = ""
        elif u in ("FILTER", "OVER"):
            opener = u                                     # names the bracket that follows, not the clause around it
        elif t == ")":
            if len(stack) > 1:
                stack.pop()
        elif u == "CASE":
            cases.append((len(stack), stack[-1]))
            stack[-1] = u
        elif u == "END" and cases and cases[-1][0] == len(stack):
            stack[-1] = cases.pop()[1]
        elif u in _CLAUSES and not (u in ("WHEN", "ON") and stack[-1] not in ("CASE", "WHEN", "JOIN", "FROM", "ON")):
            stack[-1] = u
    clause = next((c for c in reversed(stack) if c), "")
    if clause in ("GROUP", "ORDER", "PARTITION"):
        clause += " BY"
    elif clause == "WHEN":
        clause = "CASE"
    where = (f" in {clause}" if clause else "") + (" (inside brackets)" if len(stack) > 1 else "")
    if gone and gone[0].upper() in _CLAUSES:
        where = f" after {clause}" if clause else ""        # a whole clause went, or its keyword changed
    if gone and not new:
        return f"dropped `{frag(gone)}`{where}"
    if new and not gone:
        after = f", after `{frag(a[max(0, i - 3):i])}`" if i else ""
        return f"added `{frag(new)}`{where}{after}"
    return f"`{frag(gone)}` became `{frag(new)}`{where}"


def case_sql(path):
    """A case's reference query with comments removed. Never printed or written whole: the report keeps clause fragments only."""
    text = path.read_text(encoding="utf-8-sig")
    lines = []
    for line in text.splitlines():
        m = mask(line)
        k = m.find("--")
        lines.append(line if k < 0 else line[:k])
    return " ".join(" ".join(lines).split()).rstrip(";").strip()


def case_pool(H):
    pool = {}
    for cid, c in sorted(H.cases.items()):
        path = HERE / ".gm" / f"{cid}.sql"
        try:
            first = path.read_text(encoding="utf-8-sig").splitlines()[0]
            ref = case_sql(path)
            muts = [(k, s) for k, s in mutants(ref, "-- ordered" in first, H.columns, H.tables)]
        except Exception:
            continue
        pool[cid] = {"ref": ref, "mutants": muts, "level": c.get("level", 0), "boss": bool(c.get("boss"))}
    return pool


def probe_cases(H, pool):
    """Mutants of each case's reference, typed and submitted. Kinds, classes and a one-line note of the change are kept."""
    out = {}
    g = H.new_game("cases")
    H.send(g, "skip all")
    blank = {"status": "revealed", "attempts": 0, "hints": 0, "xp": 0, "date": None}
    for cid, c in sorted(pool.items()):
        for other in H.cases.values():                    # open every floor, in memory only
            if other.get("boss") and other["level"] < c["level"]:
                g.state["cases"][other["id"]] = dict(blank)

        def attempt(sql):
            g.state["cases"].pop(cid, None)
            g.state["log"] = [x for x in g.state["log"] if x != cid]
            H.send(g, f"case {int(cid)}")
            text, _, crash = H.send(g, sql + ";")
            if crash:
                return "crash"
            if g._sim_ev.get("show") and not g._sim_ev["show"][-1]:
                return "error_fallback" if (g._sim_ev.get("explain") or [H.fallback])[-1] == H.fallback else "error_specific"
            text, _, crash = H.send(g, "submit")
            if crash:
                return "crash"
            if "C O R R E C T" in text:
                return "accepted"
            if "by luck" in text:                         # matched today's records, parted ways on a shadow (check.py)
                return "shadow"
            m = re.search(r"WRONG: [a-z ,]+", text)
            return ("structural" if m and STRUCT.search(m.group(0)) else "generic") if m else "other"
        rows = {"reference": attempt(c["ref"]), "classes": collections.Counter(), "accepted_semantic": 0, "tested": 0, "skipped": 0}
        trap = HERE / ".gm" / f"{cid}.trap.sql"
        if trap.is_file():
            try:
                rows["trap_file"] = attempt(case_sql(trap))
            except Exception:
                rows["trap_file"] = "unreadable"
        kinds = []
        for mk, msql in c["mutants"]:
            try:
                H.con.execute(msql)
            except Exception:
                pass
            if msql in H.con.slow or msql in H.con.big:
                rows["skipped"] += 1
                continue
            cls = attempt(msql)
            rows["tested"] += 1
            rows["classes"][cls] += 1
            kinds.append((mk, cls, describe_change(c["ref"], msql)))
            if cls == "accepted" and not mk.startswith("typo_"):
                rows["accepted_semantic"] += 1
        g.state["cases"].pop(cid, None)
        g.state["log"] = [x for x in g.state["log"] if x != cid]
        rows["classes"] = dict(rows["classes"])
        out[cid] = (rows, kinds)
    return out


def failed_probe(why):
    return {"mutants": [], "mistakes": [], "forms": [], "reference": "probe_failed: " + why[:120],
            "lock_insensitive": [], "skipped": 0, "broken": None}


def probe_lesson(H, li, S):
    results = {}
    g = H.new_game("probe")
    H.send(g, "skip all")
    H.send(g, "train")
    for di in range(len(H.LESSONS[li]["drills"])):
        did = H.drill_id(li, di)
        if did not in S:
            continue
        try:
            results[did] = probe_drill(H, g, li, di, S[did])
        except Exception as e:                             # a probe bug must not hide the other drills
            results[did] = failed_probe(repr(e))
            g = H.new_game("probe")
            H.send(g, "skip all")
            H.send(g, "train")
    return results


def probe_job(job):
    H = _W["H"]
    if job[0] == "lesson":
        return "lesson", probe_lesson(H, job[1], job[2])
    return "cases", probe_cases(H, case_pool(H))


def build_pools(H, S, probe):
    """What a simulated player may type at each drill: wrong answers already classified by the real game."""
    pools = {}
    for did, r in probe.items():
        sem, typos = [], []
        for row in r["mutants"]:
            if row["class"] in ("crash",):
                continue
            lines = [row["via"] + ";", row["input"]] if row.get("via") else (
                [row["input"], "submit"] if S[did]["kind"] in ("query", "fix") else [row["input"]])
            (typos if row["typo"] else sem).append((row["kind"], lines))
        pools[did] = {"wrong": sem, "typos": typos}
    return pools


# ----------------------------------------------------------------------------
# Instrument 2: the learner
# ----------------------------------------------------------------------------
def clamp(x, lo, hi):
    return max(lo, min(hi, x))


class Player:
    def __init__(self, H, S, pools, cpool, setting_name, seed, pid, n_cases):
        self.H, self.S, self.pools, self.cpool = H, S, pools, cpool
        self.tag = f"{seed}/{setting_name}/{pid}"
        self.rng = rng = random.Random("p/" + self.tag)
        cfg = SETTINGS[setting_name]
        g = lambda pair, lo, hi: clamp(rng.gauss(*pair), lo, hi)
        self.ability = g(cfg["ability"], 0.02, 0.98)
        self.careless = g(cfg["careless"], 0.0, 0.4)
        self.patience = g(cfg["patience"], 2.0, 40.0)
        self.n_hint = max(1, round(g(cfg["persistence"], 1, 6)))
        self.n_answer = self.n_hint + 1 + rng.randrange(3)
        self.n_next = self.n_answer + 2 + rng.randrange(3)
        self.curiosity = g(cfg["curiosity"], 0.0, 0.6)
        self.confusion = cfg["confusion"]
        self.skill, self.fluency = {}, self.ability * 0.6
        self.frust = 0.0
        self.stats = collections.Counter()
        self.history, self.crashes = [], []
        self.g = H.new_game("g/" + self.tag)
        self.n_cases = n_cases
        self.alive, self.steps, self.where = True, 0, "orientation"
        self.kinds_run = []
        self.lessons_seen = set()
        self.visits = collections.Counter()

    # --- plumbing
    def send(self, line, cont=(), secret=False):
        self.steps += 1
        self.history.append("<case query>" if secret else line)
        out, quit_now, crash = self.H.send(self.g, line, cont)
        self.stats[("typed", self.where, "chars")] += len(line) + sum(len(c) for c in cont)
        self.stats[("typed", self.where, "commands")] += 1 + len(cont)
        self.cur_chars += len(line) + 1
        self.cur_cmds += 1
        if crash:
            crash = dict(crash, where_in_game=self.where, drill=self.cur, history=list(self.history[-14:]),
                         full_history=list(self.history) if len(self.history) < 400 else None, tag=self.tag)
            self.crashes.append(crash)
            self.alive = False
            return out, "crash"
        cls = self.H.classify(out, self.g._sim_ev)
        if cls == "unknown_command":
            self.stats[("unknown_command", self.cur_kind or self.where)] += 1
        if quit_now:
            self.alive = False
        return out, cls

    cur, cur_kind, cur_chars, cur_cmds = None, None, 0, 0

    def learn(self, li, cls):
        w = MODEL["learn_weight"].get(cls, 0.1) * MODEL["learn_rate"]
        s = self.skill.get(li, 0.0)
        self.skill[li] = s + w * (1 - s)
        if cls == "accepted":
            self.fluency += 0.012 * (1 - self.fluency)

    def p_correct(self, li, S, boost, shown):
        T = MODEL["theta"]
        theta = T["const"] + T["skill"] * self.skill.get(li, 0.0) + T["fluency"] * self.fluency - S["difficulty"] + boost
        p = 1 / (1 + math.exp(-theta))
        return max(p, MODEL["answer_shown_p"]) if shown else p

    def quit(self, key):
        if key:
            self.stats[("d", key, "quit")] += 1
        self.stats[("end", "quit_frustrated")] += 1
        self.send("quit")
        self.alive = False

    # --- the playthrough
    def play(self):
        try:
            self.orientation()
            if self.alive:
                self.training()
            if self.alive and self.n_cases:
                self.cases()
            if self.alive:
                self.where = "leaving"
                self.send("quit")
        except Exception as e:                             # a simulator bug, not a game crash
            self.stats[("simulator_error", type(e).__name__ + ": " + str(e)[:80])] += 1
        st = self.g.state
        for li, lesson in enumerate(self.H.LESSONS):
            key = self.g.lesson_key(li) if hasattr(self.g, "lesson_key") else self.H.drill_id(li, len(lesson["drills"]) - 1)
            n = st.get("stars", {}).get(key)
            if n:
                self.stats[("l", li, "stars", n)] += 1
                self.stats[("l", li, "completed")] += 1
        self.stats[("players",)] += 1
        self.stats[("drills_done_total",)] += len(st.get("drills", []))
        return self.stats, self.crashes

    def orientation(self):
        rng, adv = self.rng, self.H.adv
        self.where = "orientation"
        if rng.random() < 0.08:
            self.send("skip all")
            return
        steps = getattr(adv, "TUTORIAL", [])
        for step in steps:
            if getattr(self.g, "tut", None) is None:
                break
            line = step.get("card") or re.sub(r"^Type\s+", "", step.get("do", ""))
            if rng.random() < self.careless * 2:
                self.send(rng.choice(["help", line.split()[0][:-1] if line.split() else "x", "what", line.rstrip(";")]))
            self.send(line)
            if getattr(self.g, "tut", None) is not None and adv.TUTORIAL.index(step) == self.g.tut:
                self.send("skip")                          # the step did not advance: note it and move on
                self.stats[("orientation_step_stuck", steps.index(step) + 1)] += 1
        if getattr(self.g, "tut", None) is not None:
            self.send("skip all")

    def training(self):
        H, g, rng = self.H, self.g, self.rng
        total = len(H.DRILLS)
        self.where = "training"
        self.send("train")
        while self.alive and self.steps < 9000:
            if getattr(g, "train", None) is None:
                if len(g.state.get("drills", [])) >= total:
                    self.stats[("end", "finished_training")] += 1
                    return
                self.send("train")
                if getattr(g, "train", None) is None:
                    return
            li, di = H.DRILLS[g.train]
            did = H.drill_id(li, di)
            review = bool(getattr(g, "review", None))
            if not review:
                self.visits[did] += 1
                if self.visits[did] > 2:                   # third time at a drill passed over twice: go upstairs
                    self.stats[("end", "left_with_gaps")] += 1
                    self.send("up")
                    return
                if li not in self.lessons_seen:
                    self.lessons_seen.add(li)
                    self.stats[("l", li, "reached")] += 1
                    for k in list(self.skill):
                        self.skill[k] *= 1 - MODEL["decay_between_lessons"]
                    prior = self.ability * 0.6 * math.exp(-li / 10)
                    self.skill[li] = prior + MODEL["read_gain"] * (1 - prior)
                    self.frust *= MODEL["lesson_relief"]
            self.drill(li, di, did, review)
            if self.alive and rng.random() < self.curiosity:
                self.wander()
        if self.alive:
            self.stats[("end", "step_limit")] += 1

    def drill(self, li, di, did, review):
        H, g, rng, S = self.H, self.g, self.rng, self.S[did]
        d = H.LESSONS[li]["drills"][di]
        kind = S["kind"]
        key = None if review else did
        pool = self.pools.get(did, {"wrong": [], "typos": []})
        self.cur, self.cur_kind, self.cur_chars, self.cur_cmds = did, kind, 0, 0
        attempts, boost, used_hint, used_answer = 0, 0.0, False, False
        if key:
            self.stats[("d", key, "seen")] += 1
            self.kinds_run = (self.kinds_run + [kind])[-3:]
            if len(self.kinds_run) == 3 and len(set(self.kinds_run)) == 1:
                self.frust += MODEL["monotony"]
        if rng.random() < self.confusion:
            stray = {"choice": ["submit", str(d.get("answer", 0) + 1), "answer"],
                     "blank": ["submit", S["lines"][0] + " ?", "help me"],
                     "value": ["submit", "i do not know", "the answer"],
                     "query": ["submit", "A", "run"], "fix": ["submit", "fix it", "run"]}[kind]
            self.send(rng.choice(stray))
            if key:
                self.stats[("d", key, "stray_inputs")] += 1
        tried = set()
        while self.alive:
            if self.frust > self.patience:
                return self.quit(key)
            know = rng.random() < self.p_correct(li, S, boost, used_answer)
            wrong_kind = None
            if kind == "choice":
                right = "ABC"[d.get("answer", 0)]
                left = [x for x in "ABC"[:len(d.get("options", "ABC"))] if x not in tried]
                letter = right if know or not left else rng.choice(left)
                tried.add(letter)
                lines = [letter if rng.random() > 0.3 else letter.lower()]
            else:
                lines = list(S["lines"])
                slip = rng.random() < self.careless * (1 + len(lines[0]) / 60)
                if not know and pool["wrong"]:
                    wrong_kind, lines = rng.choice(pool["wrong"])
                    lines = list(lines)
                elif (not know or slip) and pool["typos"]:
                    wrong_kind, lines = rng.choice(pool["typos"])
                    lines = list(lines)
                elif not know:
                    wrong_kind, lines = "garbled", [lines[0][:-2] or "x"] + lines[1:]
            cont = ()
            if kind in ("query", "fix", "value") and lines[0].endswith(";") and rng.random() < self.careless:
                lines[0] = lines[0][:-1]                   # the forgotten semicolon: one more ENTER
            out, cls = "", "other"
            for n, line in enumerate(lines):
                out, cls = self.send(line, cont)
                if cls == "crash":
                    if key:
                        self.stats[("d", key, "crash")] += 1
                    return
                if cls == "accepted":
                    break
                if cls.startswith("error") or cls in ("blocked", "unknown_command"):
                    break
            attempts += 1
            if cls == "accepted":
                false_pass = wrong_kind is not None and not wrong_kind.startswith("typo_") and bucket(wrong_kind) != "alternative"
                self.learn(li, "false_pass" if false_pass else "accepted")
                self.frust = max(0.0, self.frust - MODEL["relief"])
                if key:
                    self.stats[("d", key, "solved")] += 1
                    self.stats[("d", key, "attempts")] += attempts
                    self.stats[("d", key, "chars")] += self.cur_chars
                    self.stats[("d", key, "commands")] += self.cur_cmds
                    if attempts == 1 and not used_hint and not used_answer:
                        self.stats[("d", key, "first_try")] += 1
                    if false_pass:
                        self.stats[("d", key, "false_pass")] += 1
                self.cur = self.cur_kind = None
                return
            if key:
                self.stats[("d", key, "miss_" + cls)] += 1
            self.learn(li, cls)
            boost += MODEL["retry_boost"].get(cls, 0.2)
            if "Hint: " in out:
                boost += MODEL["tip_boost"]
                if key:
                    self.stats[("d", key, "tip_shown")] += 1
            self.frust += MODEL["frustration"].get(cls, 0.5) + MODEL["retype_cost_per_100_chars"] * len(lines[0]) / 100
            if not used_hint and attempts >= self.n_hint:
                used_hint = True
                self.send("hint")
                boost += MODEL["hint_boost"]
                if key:
                    self.stats[("d", key, "hint")] += 1
            elif not used_answer and attempts >= self.n_answer:
                used_answer = True
                self.send("answer")
                if key:
                    self.stats[("d", key, "answer")] += 1
            elif attempts >= self.n_next:
                self.send("next")
                if key:
                    self.stats[("d", key, "next")] += 1
                    self.stats[("d", key, "attempts")] += attempts
                    self.stats[("d", key, "chars")] += self.cur_chars
                    self.stats[("d", key, "commands")] += self.cur_cmds
                self.cur = self.cur_kind = None
                return

    def wander(self):
        H, g, rng = self.H, self.g, self.rng
        self.where = "wandering"
        self.cur_kind = None
        things = []
        try:
            things = sorted(g.place().get("things", {}))
        except Exception:
            pass
        act = rng.choice(["look", "talk", "examine", "inventory", "map", "status", "lessons", "sheet", "help", "peek",
                          "tables", "describe", "puzzle", "review", "egg", "lesson", "hint", "sound", "trade", "verb"])
        if act == "examine":
            self.send("examine " + (rng.choice(things) if things and rng.random() < 0.8 else rng.choice(["door", "", "the keeper", "chalk keeper"])))
        elif act == "peek":
            t = rng.choice(H.tables)
            self.send(rng.choice([f"peek {t}", f"peek {t} {rng.choice(H.columns)}", "peek", f"peek {t}.Region"]))
        elif act == "describe":
            self.send(rng.choice(["describe " + rng.choice(H.tables), "describe", "desc " + rng.choice(H.tables) + ";"]))
        elif act == "egg":
            self.send(rng.choice(["coffee", "xyzzy", "north", "south", "up" if rng.random() < 0.1 else "lift"]))
        elif act == "verb":
            self.send(rng.choice(["take chalk", "read note", "open cabinets", "drink tea", "dance", "hello", "thanks"]))
        elif act == "trade":
            self.send(rng.choice(["trade amber", "trade", "trade green"]))
        elif act == "puzzle":
            self.send("puzzle")
            p = getattr(g, "puzzle", None)
            if p:
                order = list(p["order"])
                right = " ".join(str(order.index(k) + 1) for k in range(len(order)))
                for _ in range(3):
                    if rng.random() < 0.6:
                        break
                    bad = list(range(1, len(order) + 1))
                    rng.shuffle(bad)
                    self.send(" ".join(map(str, bad)))
                    if not getattr(g, "puzzle", None):
                        break
                if getattr(g, "puzzle", None):
                    self.send(right)
                self.stats[("puzzle", "solved" if not getattr(g, "puzzle", None) else "left_open")] += 1
        else:
            self.send(act)
        self.where = "training"

    def cases(self):
        H, g, rng = self.H, self.g, self.rng
        self.where = "cases"
        self.cur = self.cur_kind = None
        case_lessons = getattr(H.adv, "CASE_LESSONS", {})
        for _ in range(self.n_cases):
            if not self.alive:
                return
            self.send("case")
            try:
                c = g.case
            except Exception:
                c = None
            if not c or c["id"] not in self.cpool:
                return
            cid, P = c["id"], self.cpool[c["id"]]
            self.stats[("c", cid, "seen")] += 1
            ls = [x - 1 for x in case_lessons.get(cid, [])] or list(self.skill)
            skill = sum(self.skill.get(x, 0.0) for x in ls) / max(1, len(ls))
            diff = 1.6 + MODEL["difficulty"]["per_char"] * len(P["ref"]) + (0.6 if P["boss"] else 0)
            boost, attempts, hints = 0.0, 0, 0
            while self.alive:
                if self.frust > self.patience:
                    self.stats[("c", cid, "quit")] += 1
                    return self.quit(None)
                theta = MODEL["theta"]["const"] + 3.0 * skill + 2.0 * self.fluency - diff + boost
                know = rng.random() < 1 / (1 + math.exp(-theta))
                sql = P["ref"] if know or not P["mutants"] else rng.choice(P["mutants"])[1]
                out, cls = self.send(sql + ";", secret=True)
                attempts += 1
                if cls == "crash":
                    return
                if not cls.startswith("error"):
                    out, cls = self.send("submit")
                    if cls == "crash":
                        return
                    if "C O R R E C T" in out:
                        self.stats[("c", cid, "solved")] += 1
                        self.stats[("c", cid, "attempts")] += attempts
                        if attempts == 1:
                            self.stats[("c", cid, "first_try")] += 1
                        if not know:
                            self.stats[("c", cid, "false_pass")] += 1
                        self.frust = max(0.0, self.frust - 2 * MODEL["relief"])
                        break
                    m = re.search(r"WRONG: [a-z ,]+", out)
                    cls = "structural" if m and STRUCT.search(m.group(0)) else "generic"
                self.stats[("c", cid, "miss_" + cls)] += 1
                boost += MODEL["retry_boost"].get(cls, 0.2)
                self.frust += MODEL["frustration"].get(cls, 0.5) + MODEL["retype_cost_per_100_chars"] * len(sql) / 100
                if attempts >= self.n_hint + 1 and hints < 3 and attempts % 2 == 0:
                    self.send("talk" if hints == 0 and rng.random() < 0.5 else "hint")
                    hints += 1
                    boost += MODEL["hint_boost"]
                    self.stats[("c", cid, "hint")] += 1
                if attempts >= self.n_next + 3:
                    self.stats[("c", cid, "abandoned")] += 1
                    return


_W = {}


def walk(H):
    """One player, no mistakes: the orientation as the Registrar asks for it, then every drill answered with its
    own reference. Shows whether each lesson can be completed on the records this machine holds."""
    adv = H.adv
    g = H.new_game("walk")
    crashes, stuck, unfilled = [], [], []

    def send(line, at):
        out, _, crash = H.send(g, line)
        if crash:
            crashes.append((at, crash))
        if re.search(r"\{[a-z_]+(:[wW]ord)?\}", out) and at not in unfilled:
            unfilled.append(at)                            # a figure the game should have worked out, printed as written
        return out

    for _ in range(len(getattr(adv, "TUTORIAL", [])) * 2):
        if getattr(g, "tut", None) is None:
            break
        i, step = g.tut, (g.step() if hasattr(g, "step") else adv.TUTORIAL[g.tut])
        at, kind = f"orientation step {i + 1}", step["kind"]
        if kind == "cmd":
            send(re.sub(r"^Type\s+", "", step["do"]), at)
        elif kind == "choice":
            send("ABC"[step["answer"]], at)
        elif kind == "ask":
            wants = list(step.get("answers", []))
            if step.get("answer_sql"):
                wants += [r[0] for r in g.con.execute(step["answer_sql"]).fetchall()]
            send(str(wants[0]) if wants else "?", at)
        else:
            send((step.get("match") or step.get("card")).rstrip(";") + ";", at)
            if kind == "slip":
                send("submit", at)
        if g.tut == i:
            stuck.append(at)
            send("skip", at)
    orientation = getattr(g, "tut", None) is None and "Orientation Day" in g.state.get("badges", [])
    send("train", "train")
    for _ in range(len(H.DRILLS) + 10):
        if getattr(g, "train", None) is None:
            break
        li, di = H.DRILLS[g.train]
        d, did = H.LESSONS[li]["drills"][di], H.drill_id(li, di)
        if did in g.state["drills"]:
            break
        kind = d.get("kind", "query")
        if kind == "choice":
            send("ABC"[d["answer"]], did)
        elif kind == "blank":
            send(str(d["fill"]), did)
        elif kind == "value":
            try:
                send(fmt_value(g.con.execute(d["sql"]).fetchall()[0][0]), did)
            except Exception:
                pass
        else:
            send(one_line(d["sql"]) + ";", did)
            send("submit", did)
        if did not in g.state["drills"]:
            stuck.append(did)
            send("next", did)
    lessons = [li for li, lesson in enumerate(H.LESSONS) if lesson["drills"]]
    done = [li for li in lessons if all(H.drill_id(li, k) in g.state["drills"] for k in range(len(H.LESSONS[li]["drills"])))]
    items = sum(1 for li in lessons if H.LESSONS[li].get("quest", {}).get("item") in g.state.get("items", []))
    return {"drills": len(H.DRILLS), "lessons": len(lessons), "completed": len(done), "items": items, "stuck": stuck,
            "crashes": crashes, "orientation": orientation, "unfilled": unfilled,
            "set_aside": sum(len(x) for x in getattr(adv, "EVERY", [])) - len(H.DRILLS)}


def worker_init(tmp, S, pools, cpool_wanted):
    H = Harness(Path(tmp) / f"w{os.getpid()}")
    _W.update(H=H, S=S, pools=pools, cpool=case_pool(H) if cpool_wanted else {})


def worker_run(job):
    setting, seed, start, stop, n_cases = job
    stats, crashes = collections.Counter(), []
    for pid in range(start, stop):
        p = Player(_W["H"], _W["S"], _W["pools"], _W["cpool"], setting, seed, pid, n_cases)
        st, cr = p.play()
        stats.update(st)
        crashes.extend(cr)
    return setting, list(stats.items()), crashes


# ----------------------------------------------------------------------------
# Reports
# ----------------------------------------------------------------------------
def digest(paths):
    h = hashlib.sha256()
    for name in paths:
        p = HERE / name
        files = sorted(x for x in p.rglob("*") if x.is_file()) if p.is_dir() else ([p] if p.is_file() else [])
        h.update(f"{name}:{len(files)}".encode())
        for f in files:
            h.update(str(f.relative_to(HERE)).encode())
            h.update(f.read_bytes())
    return h.hexdigest()


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for pos, i in enumerate(order):
            r[i] = pos
        return r
    if len(xs) < 3:
        return None
    a, b = ranks(xs), ranks(ys)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return round(num / den, 3) if den else None


def summarise_setting(H, S, stats):
    players = stats.get(("players",), 0)
    drills, order = {}, [H.drill_id(li, di) for li, di in H.DRILLS]
    for did in order:
        g = lambda k: stats.get(("d", did, k), 0)
        seen = g("seen")
        misses = {k: g("miss_" + k) for k in ("targeted", "structural", "generic", "error_specific", "error_fallback", "unknown_command", "other", "blocked")}
        total_miss = sum(misses.values())
        closed = g("solved") + g("next")
        drills[did] = {
            "seen": seen, "reach_pct": pct(seen, players), "first_try_pct": pct(g("first_try"), seen),
            "solved_pct": pct(g("solved"), seen), "mean_attempts": round(g("attempts") / closed, 2) if closed else None,
            "misses": total_miss, "miss_targeted_pct": pct(misses["targeted"], total_miss),
            "miss_structural_pct": pct(misses["structural"], total_miss), "miss_generic_pct": pct(misses["generic"], total_miss),
            "miss_error_pct": pct(misses["error_specific"] + misses["error_fallback"], total_miss),
            "hint_pct": pct(g("hint"), seen), "answer_pct": pct(g("answer"), seen), "next_pct": pct(g("next"), seen),
            "quit_pct": pct(g("quit"), seen), "quits": g("quit"), "false_pass_pct": pct(g("false_pass"), seen),
            "mean_chars": round(g("chars") / closed, 1) if closed else None,
            "mean_commands": round(g("commands") / closed, 2) if closed else None, "crashes": g("crash"),
        }
    lessons = []
    for li, lesson in enumerate(H.LESSONS):
        ids = [H.drill_id(li, k) for k in range(len(lesson["drills"]))]
        reached, done = stats.get(("l", li, "reached"), 0), stats.get(("l", li, "completed"), 0)
        stars = {n: stats.get(("l", li, "stars", n), 0) for n in (1, 2, 3)}
        ft = [drills[i]["first_try_pct"] for i in ids if drills[i]["first_try_pct"] is not None]
        lessons.append({
            "lesson": li + 1, "title": lesson.get("title", ""), "reached_pct": pct(reached, players), "completed_pct": pct(done, players),
            "stars_pct": {str(n): pct(stars[n], done) for n in (1, 2, 3)},
            "mean_first_try_pct": round(sum(ft) / len(ft), 1) if ft else None,
            "quits": sum(drills[i]["quits"] for i in ids),
            "hint_per_100_players": pct(sum(stats.get(("d", i, "hint"), 0) for i in ids), reached),
            "answer_per_100_players": pct(sum(stats.get(("d", i, "answer"), 0) for i in ids), reached),
            "next_per_100_players": pct(sum(stats.get(("d", i, "next"), 0) for i in ids), reached),
            "chars_per_player": round(sum(stats.get(("d", i, "chars"), 0) for i in ids) / reached) if reached else None,
            "commands_per_player": round(sum(stats.get(("d", i, "commands"), 0) for i in ids) / reached, 1) if reached else None,
        })
    spikes = []
    for n, did in enumerate(order):
        mine = drills[did]["first_try_pct"]
        near = [drills[order[k]]["first_try_pct"] for k in range(max(0, n - 2), min(len(order), n + 3)) if k != n]
        near = [x for x in near if x is not None]
        if mine is not None and near and mine <= sum(near) / len(near) - 20:
            spikes.append({"id": did, "first_try_pct": mine, "neighbours_pct": round(sum(near) / len(near), 1)})
    ends = {k[1]: v for k, v in stats.items() if k[0] == "end"}
    cases = {}
    for k, v in stats.items():
        if k[0] == "c":
            cases.setdefault(k[1], {})[k[2]] = v
    return {"players": players, "drills": drills, "lessons": lessons, "spikes": spikes, "endings": ends,
            "unknown_command": {k[1]: v for k, v in stats.items() if k[0] == "unknown_command"},
            "typed": {f"{k[1]}_{k[2]}": v for k, v in stats.items() if k[0] == "typed"},
            "puzzles": {k[1]: v for k, v in stats.items() if k[0] == "puzzle"},
            "orientation_stuck": {str(k[1]): v for k, v in stats.items() if k[0] == "orientation_step_stuck"},
            "simulator_errors": {k[1]: v for k, v in stats.items() if k[0] == "simulator_error"},
            "mean_drills_done": round(stats.get(("drills_done_total",), 0) / players, 1) if players else None,
            "cases": cases}


def static_findings(H, S):
    order = [H.drill_id(li, di) for li, di in H.DRILLS]
    letter = {"choice": "c", "blank": "b", "query": "q", "fix": "f", "value": "v"}
    lessons, runs = [], []
    for li, lesson in enumerate(H.LESSONS):
        ids = [H.drill_id(li, k) for k in range(len(lesson["drills"]))]
        seq = "".join(letter[S[i]["kind"]] for i in ids)
        typing = sum(S[i]["typing"] for i in ids)
        lessons.append({"lesson": li + 1, "kinds": seq, "typing": typing, "drills": len(ids),
                        "longest_answer": max((S[i]["typing"] for i in ids), default=0),
                        "first_typed_query_at": next((k + 1 for k, i in enumerate(ids) if S[i]["kind"] in ("query", "fix", "value")), None)})
        for mt in re.finditer(r"[qf]{3,}", seq):
            runs.append({"lesson": li + 1, "from": mt.start() + 1, "to": mt.end(), "kinds": mt.group(0)})
    jumps = []
    for a, b in zip(lessons, lessons[1:]):
        if a["typing"] and b["typing"] / a["typing"] >= 1.5:
            jumps.append({"lesson": b["lesson"], "typing": b["typing"], "previous": a["typing"], "ratio": round(b["typing"] / a["typing"], 2)})
    spikes = []
    for n, did in enumerate(order):
        near = [S[order[k]]["difficulty"] for k in range(max(0, n - 2), min(len(order), n + 3)) if k != n and S[order[k]]["kind"] == S[did]["kind"]]
        if len(near) >= 1 and S[did]["difficulty"] >= sum(near) / len(near) + 0.9:
            spikes.append({"id": did, "difficulty": S[did]["difficulty"], "same_kind_neighbours": round(sum(near) / len(near), 2), "typing": S[did]["typing"]})
    unshown = [{"id": d, "lesson": S[d]["lesson"], "words": S[d]["unshown"], "not_in_drill_text_either": S[d]["unshown_not_even_in_drill_text"]}
               for d in order if S[d]["unshown"]]
    longest = sorted(((d, S[d]["typing"]) for d in order), key=lambda t: -t[1])[:12]
    return {"lessons": lessons, "typing_runs": runs, "longest_answers": longest, "typing_jumps": jumps, "difficulty_proxy_spikes": spikes, "words_not_shown_before_needed": unshown}


def probe_summary(H, S, probe):
    order = [H.drill_id(li, di) for li, di in H.DRILLS]
    by_kind = collections.defaultdict(collections.Counter)
    by_mut = collections.defaultdict(collections.Counter)
    explain = collections.defaultdict(collections.Counter)
    accepted, lessons, mistakes, forms, bad_refs, brokens, locks, crashes = [], [], collections.Counter(), collections.defaultdict(collections.Counter), [], [], [], []
    dead = []
    form_examples = {}
    for did in order:
        r = probe[did]
        if r["reference"] != "accepted":
            bad_refs.append({"id": did, "got": r["reference"]})
        for row in r["mutants"]:
            group = "typo" if row["typo"] else "semantic"
            by_kind[(S[did]["kind"], group)][row["class"]] += 1
            by_mut[row["kind"]][row["class"]] += 1
            if row["class"].startswith("error"):
                explain[row["kind"]][(row["class"], (row.get("explain") or "")[:60])] += 1
            if row["class"] == "crash":
                crashes.append({"drill": did, "input": row["input"], "crash": row.get("crash")})
        acc = [row for row in r["mutants"] if row["class"] == "accepted" and not row["typo"]]
        if acc:
            kinds = collections.Counter(row["kind"] for row in acc)
            accepted.append({"id": did, "lesson": S[did]["lesson"], "kind": S[did]["kind"],
                             "by_shape_only": bool(H.LESSONS[S[did]["lesson"] - 1]["drills"][S[did]["pos"] - 1].get("shape")),
                             "mutants": dict(kinds), "on_topic": sorted({row["kind"] for row in acc if row["on_topic"]}),
                             "data_cannot_tell": sorted({row["kind"] for row in acc if bucket(row["kind"]) == "data"}),
                             "row_order_luck": sorted({row["kind"] for row in acc if bucket(row["kind"]) == "order_luck"}),
                             "valid_alternative": sorted({row["kind"] for row in acc if bucket(row["kind"]) == "alternative"}),
                             "examples": [row["input"] if isinstance(row["input"], str) else row["input"][0] for row in acc[:3]]})
        for mrow in r["mistakes"]:
            mistakes[mrow["state"]] += 1
            if mrow["state"] != "reached":
                dead.append({"id": did, "entry": mrow["n"], "state": mrow["state"]})
        for f in r["forms"]:
            forms[(S[did]["kind"] if S[did]["kind"] != "fix" else "query", f["form"])][f["class"] + ("+slip" if f.get("slip") and f["class"] in ("other", "unknown_command") else "")] += 1
            if f.get("says"):
                form_examples.setdefault((S[did]["kind"] if S[did]["kind"] != "fix" else "query", f["form"], f["class"]), f["says"])
        if r.get("broken") is not None:
            brokens.append({"id": did, "resubmitting_the_broken_query": r["broken"]})
        if r.get("lock_insensitive"):
            locks.append({"id": did, "lesson": S[did]["lesson"], "kinds": sorted({x["kind"] for x in r["lock_insensitive"]}),
                          "data_cannot_tell": sorted({x["kind"] for x in r["lock_insensitive"] if bucket(x["kind"]) != "alternative"}),
                          "on_topic": sorted({x["kind"] for x in r["lock_insensitive"] if x["on_topic"]})})
    for li, lesson in enumerate(H.LESSONS):
        c = collections.Counter()
        for k in range(len(lesson["drills"])):
            for row in probe[H.drill_id(li, k)]["mutants"]:
                if not row["typo"] and S[H.drill_id(li, k)]["kind"] in ("query", "fix", "blank"):
                    c[row["class"]] += 1
        n = sum(c.values())
        lessons.append({"lesson": li + 1, "mutants": n, "accepted_pct": pct(c["accepted"], n), "targeted_pct": pct(c["targeted"], n),
                        "structural_pct": pct(c["structural"], n), "generic_pct": pct(c["generic"], n),
                        "error_pct": pct(c["error_specific"] + c["error_fallback"], n)})
    generic_heavy = []
    for did in order:
        if S[did]["kind"] not in ("query", "fix"):
            continue
        c = collections.Counter(row["class"] for row in probe[did]["mutants"] if not row["typo"])
        n = sum(c.values())
        if n >= 4:
            generic_heavy.append({"id": did, "lesson": S[did]["lesson"], "mutants": n, "generic": c["generic"], "targeted": c["targeted"],
                                  "structural": c["structural"], "accepted": c["accepted"], "generic_pct": pct(c["generic"], n),
                                  "generic_kinds": sorted({row["kind"] for row in probe[did]["mutants"] if row["class"] == "generic" and not row["typo"]})})
    generic_heavy.sort(key=lambda x: (-x["generic"], x["id"]))
    tips = [dict(probe[d]["tip_query"], id=d) for d in order if probe[d].get("tip_query")]
    return {
        "tip_queries": {"tested": len(tips),
                        "do_not_run_as_quoted_often_a_fragment": [t["id"] for t in tips if t["class"].startswith("error") or t["class"] in ("unknown_command", "crash")],
                        "cut_off_on_screen": [{"id": t["id"], "rows": t["rows"], "shown": t["rows_shown"], "kind": S[t["id"]]["kind"],
                                               "answer_on_screen": t["answer_on_screen"]} for t in tips if t["rows_shown"]]},
        "outcomes_by_drill_kind": {f"{k[0]}/{k[1]}": dict(v) for k, v in sorted(by_kind.items())},
        "outcomes_by_mutation": {k: dict(v) for k, v in sorted(by_mut.items())},
        "error_explanations": {k: [{"class": c[0], "explanation": c[1], "n": n} for c, n in v.most_common()] for k, v in sorted(explain.items())},
        "accepted_wrong": accepted, "per_lesson": lessons, "mistakes_reachability": dict(mistakes), "mistakes_not_reached": dead,
        "forms": {f"{k[0]}/{k[1]}": dict(v) for k, v in sorted(forms.items())},
        "form_examples": {"/".join(k): v for k, v in sorted(form_examples.items())},
        "lock_ties": [{"id": d, "answers": probe[d]["lock_tie"]} for d in order if probe[d].get("lock_tie")],
        "locks_top_of_list_checked": sum(1 for d in order if probe[d].get("lock_tie") is not None),
        "references_not_accepted": bad_refs, "broken_queries": brokens, "locks_insensitive": locks,
        "generic_heavy": generic_heavy, "crashes": crashes,
        "skipped_slow_or_huge": sum(probe[d]["skipped"] for d in order),
    }


def summarise_cases(cprobe):
    """Totals of the case probe, and for each case the mutants that were accepted (kind and a note of the change)."""
    cp_classes, cp_kind, per_case, accepted = collections.Counter(), collections.Counter(), {}, {}
    for cid, (rows, kinds) in sorted(cprobe.items()):
        cp_classes.update(rows["classes"])
        per_case[cid] = dict(rows)
        accepted[cid] = []
        for mk, cls, what in kinds:
            if cls == "accepted" and not mk.startswith("typo_"):
                cp_kind[mk] += 1
                accepted[cid].append({"kind": mk, "bucket": bucket(mk), "change": what})
    return {
        "cases": len(cprobe), "reference_accepted": sum(r["reference"] == "accepted" for r, _ in cprobe.values()),
        "trap_files": sum("trap_file" in r for r, _ in cprobe.values()),
        "trap_rejected": sum(r.get("trap_file") in ("structural", "generic") for r, _ in cprobe.values()),
        "shadow_files": sum((HERE / ".gm" / f"{cid}.shadow.sql").is_file() for cid in cprobe),
        "tested": sum(r["tested"] for r, _ in cprobe.values()), "classes": dict(cp_classes),
        "accepted_semantic": sum(r["accepted_semantic"] for r, _ in cprobe.values()),
        "cases_accepting_wrong": sum(1 for r, _ in cprobe.values() if r["accepted_semantic"]),
        "accepted_by_kind": dict(sorted(cp_kind.items())),
        "per_case": per_case, "accepted_mutants": accepted,
    }


def cases_section(cp):
    """Section A7 as lines of markdown. Clause fragments only: no whole query and no result row is ever written."""
    out = ["### A7. Cases (kinds, counts and, for accepted mutants, the clause that was changed)", "",
           f"- Reference accepted: {cp['reference_accepted']} of {cp['cases']}. Trap file rejected: {cp['trap_rejected']} of {cp['trap_files']}. "
           f"Mutants typed: {cp['tested']}; outcomes: {cp['classes']}.",
           f"- Shadows (`.gm/NNN.shadow.sql`, run by the same judge the game uses): {cp.get('shadow_files', 0)} cases have one. "
           f"{cp['classes'].get('shadow', 0)} mutants matched today's records and were rejected on a shadow; "
           "the accepted counts below are what is left after that.",
           f"- Cases accepting at least one semantically wrong mutant: {cp['cases_accepting_wrong']} of {cp['cases']} "
           f"({cp['accepted_semantic']} mutants). Kinds, across all cases: {cp['accepted_by_kind']}.",
           "- Each accepted mutant is listed below. `alternative` marks a kind that is usually another right way to write "
           "the query, `order_luck` a sort that happened to come out right, `data` a change this snapshot cannot see. "
           "The label is a guess from the kind alone: whether a mutant is harmless is a judgement about the case.", ""]
    for cid, rows in cp.get("accepted_mutants", {}).items():
        r = cp["per_case"][cid]
        out.append(f"**Case {cid}**: {r['tested']} mutants typed, {len(rows)} accepted"
                   + (f", {r['skipped']} skipped (slow or huge)" if r.get("skipped") else "")
                   + ("" if r["reference"] == "accepted" else f"; REFERENCE {r['reference']}")
                   + ("" if r.get("trap_file") in ("structural", "generic", None) else f"; TRAP FILE {r['trap_file']}"))
        out.append("")
        for x in rows:
            out.append(f"- `{x['kind']}` ({x['bucket']}): {x['change']}")
        if rows:
            out.append("")
    return out


def write_report(out_dir, data):
    L = []
    w = L.append
    meta, P, ST, sims = data["meta"], data["probe"], data["static"], data["simulation"]
    base = sims["baseline"]
    w("# SELECT * FROM BASEMENT: simulator report")
    w("")
    w(f"{meta['drills']} drills in {meta['lessons']} lessons, {meta['cases']} cases. Seed {meta['seed']}, "
      f"{meta['players']} players per setting x {len(sims)} settings, {meta['seconds_total']} s in all "
      f"(probe {meta['seconds_probe']} s, players {meta['seconds_players']} s, {meta['jobs']} processes).")
    w(f"Real progress untouched: **{meta['protected_unchanged']}**. Game files edited by someone during the run: {meta['game_files_changed_during_run']}.")
    w("")
    w("One departure from the real game: the simulator's database connection runs on one thread, so that queries without "
      "ORDER BY return rows in the same order every run. In the real game that order can vary, so a verdict on such a query can too.")
    w("")
    w("**How far to trust what.** Part A is MEASURED: real inputs typed into the real game, real responses classified. "
      "Part B is STATIC: read off the lesson files. Part C is MODELLED: the game is real but the player is invented "
      "(MODEL in simulate.py), so its rates and quit points show where the design is sensitive, not what a person will do.")
    w("")
    w("## A. Measured: the mutation probe")
    w("")
    w("Every wrong answer typed, by outcome (semantic = slip of the mind; typo = slip of the hand). "
      "targeted = a `mistakes` message; structural = row or column count, or order; generic = \"some values differ\", "
      "\"Not that one\", \"The lock does not turn\".")
    w("")
    classes = ["accepted", "targeted", "structural", "generic", "error_specific", "error_fallback", "unknown_command", "other"]
    w("| drill kind / mutant | n | " + " | ".join(classes) + " |")
    w("|---|---|" + "---|" * len(classes))
    for k, v in P["outcomes_by_drill_kind"].items():
        n = sum(v.values())
        w(f"| {k} | {n} | " + " | ".join(str(v.get(c, 0)) for c in classes) + " |")
    w("")
    acc = P["accepted_wrong"]
    weak = [a for a in acc if (a["data_cannot_tell"] or a["row_order_luck"]) and not a["by_shape_only"]]
    alt = collections.Counter(k for a in acc for k in a["valid_alternative"])
    w(f"### A1. Wrong answers accepted as correct: {len(weak)} drills where it matters ({len(acc)} accept some mutant)")
    w("")
    w("A mutant that passes is one of three things. **Data cannot tell**: a real mistake the drill's data fails to expose. "
      "**Row-order luck**: an ordered drill passed with no ORDER BY (or without its tie-break) because the rows happened to arrive sorted. "
      "**Valid alternative**: another right way to write it on this schema (not a weakness; kinds in ALTERNATIVE in simulate.py).")
    w("")
    for a in sorted(weak, key=lambda a: (a["lesson"], a["id"])):
        parts = []
        if a["data_cannot_tell"]:
            parts.append("data cannot tell: " + ", ".join(a["data_cannot_tell"]))
        if a["row_order_luck"]:
            parts.append("row-order luck: " + ", ".join(a["row_order_luck"]))
        w(f"- L{a['lesson']} `{a['id']}` ({a['kind']}): " + "; ".join(parts))
    w(f"- Valid alternatives accepted, by kind (drills): " + ", ".join(f"{k} {n}" for k, n in alt.most_common()) + ".")
    w("- Note: boundary flips (> for >=) on sums of money or on text dates pass because no value sits exactly on the threshold; "
      "they are listed, but only a threshold on a count can be made to bite.")
    w("")
    li = P["locks_insensitive"]
    lt = [x for x in li if x["data_cannot_tell"]]
    w(f"### A2. Locks: {len(lt)} of {meta['locks']} open with the answer of a mistaken query ({len(li)} with a valid alternative)")
    w("")
    w("- " + ("; ".join(f"L{x['lesson']} `{x['id']}` {', '.join(x['data_cannot_tell'])}" for x in lt) or "None beyond valid alternatives."))
    ties = P["lock_ties"]
    w(f"- Top-of-the-list locks (ORDER BY ... LIMIT 1) checked for a tie in first place: {P['locks_top_of_list_checked']}; tied: "
      + (", ".join(f"`{t['id']}`" for t in ties) or "none") + ".")
    w("- Wrong values typed at locks always get the same line, \"The lock does not turn\": no targeted feedback exists for this kind.")
    w("")
    w("### A3. Per lesson: feedback on wrong queries (measured) and typing load (static)")
    w("")
    w("Kinds: c choice, b blank, q query, f fix-it, v lock. Percentages are of semantic mutants of query, fix-it and blank drills.")
    w("")
    w("| L | kinds | min chars | longest | mutants | accepted % | targeted % | structural % | generic % | error % |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for x, y in zip(P["per_lesson"], ST["lessons"]):
        w(f"| {x['lesson']} | {y['kinds']} | {y['typing']} | {y['longest_answer']} | {x['mutants']} | {x['accepted_pct']} | {x['targeted_pct']} | {x['structural_pct']} | {x['generic_pct']} | {x['error_pct']} |")
    w("")
    w("Query drills where most wrong answers get only \"some values differ\" (candidates for new `mistakes` entries):")
    w("")
    for x in P["generic_heavy"][:10]:
        w(f"- L{x['lesson']} `{x['id']}`: {x['generic']} of {x['mutants']} generic, {x['targeted']} targeted ({', '.join(x['generic_kinds'][:6])})")
    w("")
    mr = P["mistakes_reachability"]
    w(f"### A4. Documented `mistakes`: {mr.get('reached', 0)} of {sum(mr.values())} reachable")
    w("")
    for state, n in sorted(mr.items()):
        if state != "reached":
            ids = [f"`{d['id']}`#{d['entry']}" for d in P["mistakes_not_reached"] if d["state"] == state]
            w(f"- {state}: {n}. " + ", ".join(ids[:14]) + (" ..." if len(ids) > 14 else ""))
    bq = collections.Counter(b["resubmitting_the_broken_query"] for b in P["broken_queries"])
    w(f"- Retyping a FIX IT drill's broken query unchanged gives: {dict(bq)}")
    tq = P["tip_queries"]
    locks_cut = [t for t in tq["cut_off_on_screen"] if t["kind"] == "value"]
    w(f"- Complete queries quoted in tips, typed as quoted: {tq['tested'] - len(tq['do_not_run_as_quoted_often_a_fragment'])} run; "
      f"{len(tq['cut_off_on_screen'])} return more rows than the screen shows. Locks among them, where the tip says to read the answer off the list: "
      + (", ".join(f"`{t['id']}` ({t['rows']} rows, {t['shown']} shown, answer on screen: {t['answer_on_screen']})" for t in locks_cut) or "none") + ".")
    if P["references_not_accepted"]:
        w("- **Reference answers the game itself does not accept:** " + ", ".join(f"`{b['id']}` ({b['got']})" for b in P["references_not_accepted"][:12]))
    else:
        w("- Every drill's own reference answer is accepted.")
    w("")
    w("### A5. Database errors: is the plain-language sentence specific?")
    w("")
    w("| slip | specific | fallback | not SQL at all | most common sentence |")
    w("|---|---|---|---|---|")
    rows = []
    for k, v in P["error_explanations"].items():
        spec = sum(x["n"] for x in v if x["class"] == "error_specific")
        fb = sum(x["n"] for x in v if x["class"] == "error_fallback")
        unk = P["outcomes_by_mutation"].get(k, {}).get("unknown_command", 0)
        rows.append((k.startswith("typo_"), spec + fb + unk, f"| {k} | {spec} | {fb} | {unk} | {v[0]['explanation'][:58]} |"))
    for _, _, line in sorted(rows, key=lambda r: (-r[0], -r[1]))[:14]:
        w(line)
    w("")
    w("### A6. Input forms: the right answer, typed another way")
    w("")
    fine = []
    w("| drill kind / form | outcomes (n drills) |")
    w("|---|---|")
    for k, v in P["forms"].items():
        if set(v) == {"accepted"}:
            fine.append(k)
            continue
        say = next((t for kk, t in P["form_examples"].items() if kk.startswith(k + "/")), "")
        w(f"| {k} | " + ", ".join(f"{c} {n}" for c, n in sorted(v.items(), key=lambda t: -t[1])) + (f" · \"{say[:60]}\"" if say else "") + " |")
    w("")
    w("Accepted everywhere: " + ", ".join(fine) + ".")
    w("")
    for line in cases_section(data["cases_probe"]):
        w(line)
    crashes = data["crashes"]
    w(f"### A8. Crashes and tracebacks: {len(crashes)} distinct")
    w("")
    for c in crashes[:6]:
        w(f"- `{c['exc']}: {c['msg'][:90]}` at {' > '.join(c['where'][-2:])}; seen {c['count']} times. Repro: `{' | '.join(str(x)[:60] for x in c['repro'][:8])}`")
    if not crashes:
        w(f"- None: {meta['inputs_probe']} probe inputs and every simulated playthrough ran without an exception.")
    w("")
    w("## B. Static: read off the lesson files")
    w("")
    w("- Typing load jumps (>= 1.5x the lesson before): " + (", ".join(f"L{j['lesson']} ({j['previous']} to {j['typing']})" for j in ST["typing_jumps"]) or "none"))
    w("- Three or more typed queries in a row: " + (", ".join(f"L{r['lesson']} drills {r['from']}-{r['to']}" for r in ST["typing_runs"]) or "none"))
    w("- Longest single answers: " + ", ".join(f"`{d}` {n}" for d, n in ST["longest_answers"][:8]))
    w("- Difficulty-proxy spikes against same-kind neighbours: " + (", ".join(f"`{s['id']}` ({s['difficulty']} vs {s['same_kind_neighbours']})" for s in ST["difficulty_proxy_spikes"][:12]) or "none"))
    un = ST["words_not_shown_before_needed"]
    w(f"- Drills needing a SQL word that no card, demo or earlier drill has shown: {len(un)}. " + ", ".join(f"`{u['id']}` {'/'.join(u['words'][:3])}" for u in un[:18]))
    w("")
    w("## C. Modelled: the invented learner (baseline setting)")
    w("")
    w(f"Endings: {base['endings']}. Mean drills done: {base['mean_drills_done']} of {meta['drills']}. "
      f"\"You don't know how to\" seen {sum(base['unknown_command'].values())} times ({base['unknown_command']}).")
    w("")
    w("| L | reached % | completed % | first try % | stars 3/2/1 % | hint, answer, next per 100 | quits | chars typed | commands |")
    w("|---|---|---|---|---|---|---|---|---|")
    for x in base["lessons"]:
        s = x["stars_pct"]
        w(f"| {x['lesson']} | {x['reached_pct']} | {x['completed_pct']} | {x['mean_first_try_pct']} | {s['3']}/{s['2']}/{s['1']} | "
          f"{x['hint_per_100_players']}, {x['answer_per_100_players']}, {x['next_per_100_players']} | {x['quits']} | {x['chars_per_player']} | {x['commands_per_player']} |")
    w("")
    bd = base["drills"]
    worst = sorted((d for d in bd if bd[d]["first_try_pct"] is not None), key=lambda d: bd[d]["first_try_pct"])[:12]
    w("- Hardest drills (first try %): " + ", ".join(f"`{d}` {bd[d]['first_try_pct']}" for d in worst))
    quits = sorted(bd, key=lambda d: -bd[d]["quits"])[:12]
    w("- Where players quit (count): " + ", ".join(f"`{d}` {bd[d]['quits']}" for d in quits if bd[d]["quits"]))
    w("- Spikes (20 points below the four neighbours): " + (", ".join(f"`{s['id']}` {s['first_try_pct']} vs {s['neighbours_pct']}" for s in base["spikes"][:14]) or "none"))
    fp = sorted((d for d in bd if bd[d]["false_pass_pct"]), key=lambda d: -bd[d]["false_pass_pct"])[:10]
    w("- Passed with a mistaken answer, valid alternatives excluded (% of players at the drill): " + (", ".join(f"`{d}` {bd[d]['false_pass_pct']}" for d in fp) or "none"))
    cs = base["cases"]
    if cs:
        w("- First cases: " + "; ".join(f"{cid}: seen {v.get('seen', 0)}, solved {v.get('solved', 0)}, first try {v.get('first_try', 0)}, quit {v.get('quit', 0) + v.get('abandoned', 0)}" for cid, v in sorted(cs.items())[:5]))
    w("")
    w("### Sensitivity: which findings hold under other players")
    w("")
    sens = data["sensitivity"]
    w("| setting | finished % | mean drills | rank corr. of first-try with baseline | hardest-15 shared | quit-top-10 shared | spikes shared |")
    w("|---|---|---|---|---|---|---|")
    for name, x in sens["settings"].items():
        w(f"| {name} | {x['finished_pct']} | {x['mean_drills_done']} | {x['first_try_rank_corr']} | {x['hardest15_shared']} | {x['quit10_shared']} | {x['spikes_shared']} |")
    w("")
    w("- Hardest drills in all three settings: " + (", ".join(f"`{d}`" for d in sens["stable_hardest"]) or "none"))
    w("- Quit points in all three settings: " + (", ".join(f"`{d}`" for d in sens["stable_quits"]) or "none"))
    w("- Spikes in all three settings: " + (", ".join(f"`{d}`" for d in sens["stable_spikes"]) or "none"))
    w("- Lessons with most quits, per setting: " + "; ".join(f"{n}: " + ", ".join(f"L{l}" for l in x["top_quit_lessons"]) for n, x in sens["settings"].items()))
    w("- Caution: all three settings share one difficulty proxy, dominated by query length, so their agreement mostly "
      "restates the typing load of Part B. It shows the ranking does not hinge on the trait values; it does not validate the proxy.")
    w("- Parts A and B do not use the learner model and are identical under every setting.")
    if len(L) > 248:
        L = L[:246] + ["", "(cut at 250 lines; the rest is in report.json)"]
    (out_dir / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return len(L)


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def minimal_repro(H, crash, S):
    """Shortest input sequence found that raises the same exception."""
    def raises(lines, seed):
        g = H.new_game(seed)
        for line in lines:
            _, _, c = H.send(g, line)
            if c:
                return c["exc"] == crash["exc"] and c["where"][-1:] == crash["where"][-1:]
        return False
    hist = crash.get("history") or []
    if "<case query>" in hist[-3:]:
        return hist[-6:] + ["(a case query is redacted: not replayable from the report)"]
    did = crash.get("drill")
    if did in S:
        pre = ["skip all", "train", f"lesson {S[did]['lesson']}"] + ["next"] * (S[did]["pos"] - 1)
        for k in (1, 2, 3, 5, 8):
            try:
                if raises(pre + hist[-k:], "repro"):
                    return pre + hist[-k:]
            except Exception:
                pass
    for k in (1, 2, 3, 5, 8):
        try:
            if raises(["skip all"] + hist[-k:], "repro"):
                return ["skip all"] + hist[-k:]
        except Exception:
            pass
    full = crash.get("full_history")
    if full:
        try:
            if raises(full, "g/" + crash["tag"]):
                return full
        except Exception:
            pass
    return hist


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--players", type=int, default=2000, help="simulated players per trait setting (default 2000)")
    ap.add_argument("--seed", type=int, default=1986)
    ap.add_argument("--out", default=None, help="folder for report.md and report.json (default: <system temp>/basement_sim)")
    ap.add_argument("--jobs", type=int, default=0, help="processes (default: cores, at most 12)")
    ap.add_argument("--cases", type=int, default=3, help="cases each player tries after training (0 = none)")
    ap.add_argument("--probe-only", action="store_true")
    ap.add_argument("--walk", action="store_true",
                    help="answer every drill with its reference and report whether every lesson completes (seconds)")
    ap.add_argument("--cases-only", action="store_true",
                    help="probe the cases only and write cases_report.md and cases_report.json (about a minute)")
    args = ap.parse_args()
    real_out = sys.stdout
    try:
        real_out.reconfigure(encoding="utf-8")
    except Exception:
        pass
    log = lambda s: (real_out.write(s + "\n"), real_out.flush())
    out_dir = Path(args.out) if args.out else Path(tempfile.gettempdir()) / "basement_sim"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="basement_sim_"))
    before, files_before = digest(PROTECTED), digest(WATCHED)
    t0 = time.perf_counter()
    try:
        H = Harness(tmp / "main")
        if args.walk:
            w = walk(H)
            log(f" {w['drills']} drills in {w['lessons']} lessons walked with their reference answers ({w['set_aside']} set aside on these records).")
            log(f" Lessons completed: {w['completed']} of {w['lessons']}.  Items collected: {w['items']} of {w['lessons']}.  "
                f"Orientation finished: {w['orientation']}.  Crashes: {len(w['crashes'])}.")
            for did in w["stuck"]:
                log(f"   not accepted: {did}")
            for did in w["unfilled"]:
                log(f"   a figure was not filled in: {did}")
            for did, c in w["crashes"]:
                log(f"   crash at {did}: {c['exc']} {' < '.join(c['where'])}")
            if digest(PROTECTED) != before:
                log(" ERROR: progress.json, PROGRESS.md, .history or answers/ changed during the run.")
                sys.exit(2)
            sys.exit(1 if w["stuck"] or w["crashes"] or w["unfilled"] or w["completed"] < w["lessons"] or not w["orientation"] else 0)
        if args.cases_only:
            log(f" {len(H.cases)} cases. Probing ...")
            cp = summarise_cases(probe_cases(H, case_pool(H)))
            (out_dir / "cases_report.json").write_text(json.dumps(cp, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
            (out_dir / "cases_report.md").write_text("\n".join(cases_section(cp)) + "\n", encoding="utf-8")
            log(f" {cp['tested']} mutants typed, {cp['accepted_semantic']} accepted, in {time.perf_counter() - t0:.0f} s.")
            log(f" cases_report.md and cases_report.json written to {out_dir}")
            if digest(PROTECTED) != before:
                log(" ERROR: the save (save/, or progress.json, PROGRESS.md, .history, answers/ beside the game) changed during the run.")
                sys.exit(2)
            log(" Real progress, answers and history are byte-identical before and after.")
            return
        S = static_info(H)
        log(f" {len(H.DRILLS)} drills, {len(H.LESSONS)} lessons, {len(H.cases)} cases. Probing ...")
        jobs_n = args.jobs or min(12, os.cpu_count() or 1)
        probe_jobs = [("lesson", li, {H.drill_id(li, k): S[H.drill_id(li, k)] for k in range(len(lesson["drills"]))})
                      for li, lesson in enumerate(H.LESSONS)] + [("cases",)]
        probe, cprobe = {}, {}
        if jobs_n > 1:
            import multiprocessing as mp
            with mp.Pool(jobs_n, initializer=worker_init, initargs=(str(tmp), None, None, False)) as pool:
                for kind, res in pool.imap_unordered(probe_job, sorted(probe_jobs, key=lambda j: -len(j[2]) if len(j) > 2 else -99)):
                    (probe if kind == "lesson" else cprobe).update(res)
        else:
            _W.update(H=H)
            for job in probe_jobs:
                kind, res = probe_job(job)
                (probe if kind == "lesson" else cprobe).update(res)
        for li, di in H.DRILLS:
            probe.setdefault(H.drill_id(li, di), failed_probe("lesson file changed during the run"))
        cpool = case_pool(H) if jobs_n == 1 and args.cases else {}
        pools = build_pools(H, S, probe)
        t_probe = time.perf_counter() - t0
        log(f" probe done in {t_probe:.0f} s.")
        merged = {name: collections.Counter() for name in SETTINGS}
        raw_crashes = []
        t1 = time.perf_counter()
        if not args.probe_only and args.players > 0:
            chunk = max(5, min(50, args.players // (jobs_n * 4) or 5))
            jobs = [(name, args.seed, a, min(a + chunk, args.players), args.cases)
                    for name in SETTINGS for a in range(0, args.players, chunk)]
            if jobs_n > 1:
                with mp.Pool(jobs_n, initializer=worker_init, initargs=(str(tmp), S, pools, bool(args.cases))) as pool:
                    for n, (name, items, crashes) in enumerate(pool.imap(worker_run, jobs)):
                        merged[name].update(dict(items))
                        raw_crashes.extend(crashes)
                        if n % max(1, len(jobs) // 10) == 0:
                            log(f"   players: {n + 1} of {len(jobs)} batches")
            else:
                _W.update(H=H, S=S, pools=pools, cpool=cpool if args.cases else {})
                for job in jobs:
                    name, items, crashes = worker_run(job)
                    merged[name].update(dict(items))
                    raw_crashes.extend(crashes)
        t_players = time.perf_counter() - t1

        sims = {name: summarise_setting(H, S, merged[name]) for name in SETTINGS}
        order = [H.drill_id(li, di) for li, di in H.DRILLS]
        P = probe_summary(H, S, probe)

        def top_hard(sim, n=15):
            d = sim["drills"]
            return set(sorted((x for x in order if d[x]["first_try_pct"] is not None), key=lambda x: d[x]["first_try_pct"])[:n])

        def top_quit(sim, n=10):
            d = sim["drills"]
            return {x for x in sorted(order, key=lambda x: -d[x]["quits"])[:n] if d[x]["quits"]}
        base = sims["baseline"]
        sens = {"settings": {}}
        for name, sim in sims.items():
            both = [x for x in order if base["drills"][x]["first_try_pct"] is not None and sim["drills"][x]["first_try_pct"] is not None]
            quits_by_lesson = sorted(sim["lessons"], key=lambda l: -l["quits"])[:4]
            sens["settings"][name] = {
                "finished_pct": pct(sim["endings"].get("finished_training", 0), sim["players"]),
                "mean_drills_done": sim["mean_drills_done"],
                "first_try_rank_corr": spearman([base["drills"][x]["first_try_pct"] for x in both], [sim["drills"][x]["first_try_pct"] for x in both]),
                "hardest15_shared": len(top_hard(sim) & top_hard(base)), "quit10_shared": len(top_quit(sim) & top_quit(base)),
                "spikes_shared": len({s["id"] for s in sim["spikes"]} & {s["id"] for s in base["spikes"]}),
                "top_quit_lessons": [l["lesson"] for l in quits_by_lesson if l["quits"]],
            }
        sens["stable_hardest"] = [x for x in order if all(x in top_hard(s) for s in sims.values())]
        sens["stable_quits"] = [x for x in order if all(x in top_quit(s) for s in sims.values())]
        sens["stable_spikes"] = [x for x in order if all(x in {s["id"] for s in sim["spikes"]} for sim in sims.values())]

        # crashes: one entry per distinct place, with the shortest reproduction found
        distinct = {}
        for c in raw_crashes + [dict(x["crash"], history=[x["input"]] if isinstance(x["input"], str) else list(x["input"]),
                                     drill=x["drill"], tag="probe") for x in P["crashes"] if x.get("crash")]:
            k = (c["exc"], tuple(c["where"][-1:]))
            if k not in distinct:
                distinct[k] = dict(c, count=0)
            distinct[k]["count"] += 1
        crashes = []
        for c in distinct.values():
            c["repro"] = minimal_repro(H, c, S)
            c.pop("full_history", None)
            crashes.append(c)

        cases_probe = summarise_cases(cprobe)
        after, files_after = digest(PROTECTED), digest(WATCHED)
        data = {
            "meta": {"seed": args.seed, "players": args.players, "jobs": jobs_n, "cases_per_player": args.cases,
                     "drills": len(H.DRILLS), "lessons": len(H.LESSONS), "cases": len(H.cases),
                     "locks": sum(1 for x in S.values() if x["kind"] == "value"),
                     "inputs_probe": sum(len(r["mutants"]) + len(r["mistakes"]) + len(r["forms"]) for r in probe.values()),
                     "seconds_probe": round(t_probe), "seconds_players": round(t_players),
                     "seconds_total": round(time.perf_counter() - t0),
                     "protected_unchanged": before == after, "game_files_changed_during_run": files_before != files_after,
                     "game_files_sha256": {n: hashlib.sha256((HERE / n).read_bytes()).hexdigest()[:16] for n in WATCHED if (HERE / n).is_file()},
                     "model": MODEL, "settings": SETTINGS,
                     "measured_vs_modelled": "probe, static and crashes are measured from the real game and lesson files; "
                                             "simulation.* depends on the invented learner in MODEL"},
            "probe": P, "cases_probe": cases_probe, "static": static_findings(H, S),
            "simulation": sims, "sensitivity": sens, "crashes": crashes,
            "drills": {did: {"static": {k: v for k, v in S[did].items() if k != "lines"},
                             "probe": probe[did],
                             "simulation": {name: sims[name]["drills"][did] for name in sims}} for did in order},
        }
        (out_dir / "report.json").write_text(json.dumps(data, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
        n_lines = write_report(out_dir, data)
        log(f" report.md ({n_lines} lines) and report.json written to {out_dir}")
        log(f" {args.players} players x {len(SETTINGS)} settings in {t_players:.0f} s; total {time.perf_counter() - t0:.0f} s.")
    finally:
        sys.stdout = real_out
        shutil.rmtree(tmp, ignore_errors=True)
    if digest(PROTECTED) != before:
        log(" ERROR: the save (save/, or progress.json, PROGRESS.md, .history, answers/ beside the game) changed during the run.")
        sys.exit(2)
    log(" Real progress, answers and history are byte-identical before and after.")


if __name__ == "__main__":
    main()
