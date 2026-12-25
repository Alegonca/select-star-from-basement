"""Keeping the prose true on records nobody has seen.

The records can be made afresh, so the lessons do not quote a count or lean on a named record
the way a book can. A drill, a worked example (demo) or an orientation step may therefore carry:

  facts   {"name": "SELECT ..."}  each query returns one value, and {name} in any text of the item
          is replaced by it when the item is shown. A key may name several columns of one row:
          {"all, some": "SELECT COUNT(*), COUNT(x) FROM t"}. {name:word} spells a small whole
          number out (three), {name:Word} with a capital (Three).
  assume  ["SELECT ...", ...]     each query returns one true value for the item to make sense on
          today's records ("this venture still reaches at least two countries").

An item whose facts cannot be worked out or whose assumptions fail is set aside: a drill is not
dealt and does not count towards its lesson, a demo is not shown, an orientation step is passed
over. A demo is also left out when its query does not run or finds nothing. A lesson that loses every
demo it was written with is marked (no_demo) so the game can say so instead of showing a gap. The same happens to a drill that has stopped being a drill without saying so (survey()
lists the tests). Every lesson also gets {lock_digits} for its quest text: the number of digits
in the answer of its lock, spelt out.

Nothing here prints. survey() and demo_survey() return reason categories by id for check.py's data check.
"""
import copy
import re

import duckdb

from check import compare, norm, timed

PLACE = re.compile(r"\{(\w+)(?::(word|Word))?\}")
WORDS = ("no one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
         "sixteen seventeen eighteen nineteen twenty").split()
FACT, ASSUME = "a quoted fact cannot be worked out", "an assumption no longer holds"
NO_RUN, EMPTY = "reference does not run", "reference returns nothing"
DEMO_NO_RUN, DEMO_EMPTY = "the example does not run", "the example finds nothing"
SKIP_KEYS = {"facts", "assume", "sql", "show", "template", "fill", "id", "kind", "match", "broken_sql", "answer_sql"}


def rows(con, sql):
    return timed(con, lambda: con.execute(sql).fetchall())


def plain(v):
    """A value as the prose should print it."""
    if isinstance(v, bool) or v is None:
        return str(v)
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v).strip()
    return str(int(f)) if f == int(f) else f"{f:g}"


def facts(con, item) -> dict:
    """{name: value} for the item's facts. Raises LookupError if one cannot be worked out."""
    out = {}
    for names, sql in (item.get("facts") or {}).items():
        names = [n.strip() for n in names.split(",")]
        try:
            got = rows(con, sql)
        except duckdb.Error:
            raise LookupError(FACT) from None
        if len(got) != 1 or len(got[0]) != len(names) or any(v is None for v in got[0]):
            raise LookupError(FACT)
        out.update(zip(names, got[0]))
    return out


def assumed(con, item) -> bool:
    for sql in item.get("assume") or []:
        try:
            got = rows(con, sql)
        except duckdb.Error:
            return False
        if len(got) != 1 or not got[0] or got[0][0] is None or not bool(got[0][0]):
            return False
    return True


def fill(obj, values: dict, top=True):
    """A copy of obj with {name} filled in wherever a text has one. SQL and ids are left alone."""
    def sub(m):
        if m.group(1) not in values:
            return m.group(0)
        v = values[m.group(1)]
        text = plain(v)
        if m.group(2) and text.isdigit() and int(text) < len(WORDS):
            text = WORDS[int(text)]
            if m.group(2) == "Word":
                text = text.capitalize()
        return text
    if isinstance(obj, str):
        return PLACE.sub(sub, obj)
    if isinstance(obj, dict):
        return {k: (v if (top and k in SKIP_KEYS) or k == "sql" else fill(v, values, False)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [fill(v, values, False) for v in obj]
    if isinstance(obj, tuple):
        return tuple(fill(v, values, False) for v in obj)
    return obj


def resolve(con, item):
    """(the item with its facts filled in, None) or (the item as written, why it is set aside)."""
    if not item.get("facts") and not item.get("assume"):
        return item, None
    try:
        values = facts(con, item)
    except LookupError as e:
        return item, str(e)
    if not assumed(con, item):
        return item, ASSUME
    return (fill(item, values) if values else item), None


def lock_digits(con, lock):
    """How many digits the answer to a lesson's lock has, as a word; None if it is not a whole number."""
    if not lock or lock.get("kind") != "value":
        return None
    try:
        got = rows(con, lock["sql"])
        text = plain(got[0][0])
    except (duckdb.Error, IndexError):
        return None
    return WORDS[len(text)] if text.isdigit() and len(text) < len(WORDS) else None


def lesson_view(con, lesson, lock=None):
    """The lesson as it should be shown today: quest text filled in, demos that no longer hold left out."""
    out = dict(lesson)
    digits = lock_digits(con, lock or (lesson["drills"][-1] if lesson["drills"] else None))
    values = {"lock_digits": digits or "several"}
    for k in ("say", "quest"):
        if k in out:
            out[k] = fill(copy.deepcopy(out[k]), values, False)
    demos = []
    for demo in lesson.get("demo", []):
        shown, why = demo_view(con, demo)
        if why is None:
            demos.append(shown)
    out["demo"] = demos
    out["no_demo"] = bool(lesson.get("demo")) and not demos      # the game says so, in voice
    return out


def demo_view(con, demo):
    """(the demo with its facts filled in, None) or (the demo as written, why it is not shown today)."""
    shown, why = resolve(con, demo)
    if why:
        return demo, why
    try:
        if not rows(con, demo["sql"]):                  # an example that finds nothing shows nothing
            return demo, DEMO_EMPTY
    except duckdb.Error:
        return demo, DEMO_NO_RUN
    return shown, None


def result(con, sql, ordered=False):
    got = [tuple(norm(v) for v in r) for r in rows(con, sql)]
    return got


def drill_fault(con, d):
    """None if the drill is still a drill on these records, else a reason category."""
    shown, why = resolve(con, d)
    if why:
        return why
    kind = d.get("kind", "query")
    if kind == "choice":
        options = [" ".join(str(o).split()).lower() for o in shown["options"]]
        if len(set(options)) != len(options):
            return "two options have become the same"
        if d.get("run") and d.get("show"):
            try:
                rows(con, d["show"])
            except duckdb.Error:
                return "the query on show does not run"
        return None
    try:
        want = result(con, d["sql"])
    except duckdb.Error:
        return NO_RUN
    if not want or (kind == "value" and want[0][0] is None):
        return EMPTY
    ordered = d.get("ordered", False)
    if kind == "blank":
        try:
            got = result(con, d["template"].replace("____", str(d["fill"])))
        except duckdb.Error:
            return "the gap's own answer does not run"
        if compare(got, want, ordered) != "CORRECT":
            return "the gap's own answer no longer fits"
    if kind == "query" and d.get("broken") and not d.get("shape"):
        try:
            got = result(con, d["broken"]["sql"])
        except duckdb.Error:
            got = None
        if got is not None and compare(got, want, ordered) == "CORRECT":
            return "the broken version is no longer wrong"
    if kind in ("query", "blank") and not d.get("shape"):
        # the mistakes a drill names are what it is there to teach: if one of them now gives the right
        # result, these records cannot tell the lesson from the slip, and the drill would pass both
        for m in d.get("mistakes", []):
            sql = m.get("sql") or (d["template"].replace("____", str(m["fill"])) if kind == "blank" and m.get("fill") else None)
            if not sql:
                continue
            try:
                got = result(con, sql)
            except duckdb.Error:
                continue
            if compare(got, want, ordered) == "CORRECT":
                return "a named mistake can no longer be told from the answer"
    return None


def step_fault(con, step):
    """None if the orientation step still works on these records, else a reason category."""
    shown, why = resolve(con, step)
    if why:
        return why
    try:
        if step.get("answer_sql") and not [r for r in rows(con, step["answer_sql"]) if r[0] is not None]:
            return "the answer cannot be read off the records"
        if step.get("match") and not rows(con, step["match"]):
            return EMPTY
        if step.get("kind") == "fix" and rows(con, step["broken"].rstrip("; ")):
            return "the broken version is no longer wrong"
    except duckdb.Error:
        return NO_RUN
    return None


def totals():
    import adventure
    import lessons
    return sum(len(drills) for drills in lessons.EVERY), len(adventure.TUTORIAL)


def demo_total():
    import lessons
    return sum(len(lesson.get("demo", [])) for lesson in lessons.LESSONS)


def demo_survey(con):
    """{"lesson.position": category} for every demo not shown on these records, e.g. {"19.1": ...}.
    A lesson left with no demo at all also gets {"lesson": "no example left to show"}."""
    import lessons
    out = {}
    for li, lesson in enumerate(lessons.LESSONS):
        left = 0
        for di, demo in enumerate(lesson.get("demo", [])):
            try:
                why = demo_view(con, demo)[1]
            except (IndexError, KeyError, TypeError, ValueError):
                why = DEMO_NO_RUN
            if why:
                out[f"{li + 1}.{di + 1}"] = why
            else:
                left += 1
        if lesson.get("demo") and not left:
            out[str(li + 1)] = "no example left to show"
    return out


def survey(con):
    """({drill id: category}, {step number as text: category}) for everything set aside on these records."""
    import adventure
    import lessons
    drills, steps = {}, {}
    for li, every in enumerate(lessons.EVERY):
        for di, d in enumerate(every):
            try:
                why = drill_fault(con, d)
            except (IndexError, KeyError, TypeError, ValueError):
                why = NO_RUN
            if why:
                drills[d.get("id") or f"{li + 1}.{di + 1}"] = why
    for i, step in enumerate(adventure.TUTORIAL):
        try:
            why = step_fault(con, step)
        except (IndexError, KeyError, TypeError, ValueError):
            why = NO_RUN
        if why:
            steps[str(i + 1)] = why
    return drills, steps
