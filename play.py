"""SQL Casebook: the game.

    uv run play.py                 scoreboard and your open case
    uv run play.py case [N]        read a case (default: the open one)
    uv run play.py check [N]       check save/answers/NNN.sql
    uv run play.py hint [N]        buy the next hint (costs XP)
    uv run play.py solution [N]    give up and see the solution (0 XP)
    uv run play.py list            all cases and where you stand
    uv run play.py sync            commit your save; with a repository of your own, send and fetch it
    uv run play.py sync --to URL   connect your save to a private repository of your own (once per computer)

Your score, answers and history live in save/, which the game's repository ignores.
"""
import datetime
import json
import os
import sys
from pathlib import Path

import duckdb

import check
import build_db
import saves
from check import judge

ROOT = Path(__file__).parent
RANKS = ["Desk Officer", "Analyst", "Senior Analyst", "Data Detective", "Architect", "Principal"]
HINT_COST = [15, 30, 50]
BASE_XP, FIRST_TRY_XP, STREAK_XP, DRILL_XP = 100, 25, 10, 10
LINE = "─" * 64
# Spaced review of training drills: days until a drill is due back, by step. A clean recall of
# a due drill moves it up a step, a slip sends it to step 0, and past the last step it retires.
INTERVALS = [1, 3, 7, 16, 35]
CLEAN_STEP = len(INTERVALS) - 1      # a drill done first time without a slip comes back once, at 35 days


def today() -> datetime.date:
    """The date the game believes it is. BASEMENT_TODAY=2027-01-03 overrides it, for tests."""
    try:
        return datetime.date.fromisoformat(os.environ.get("BASEMENT_TODAY", "").strip())
    except ValueError:
        return datetime.date.today()


def shift_days(state: dict) -> list:
    """Dates (ISO text) on which a shift card was completed, oldest first."""
    days = state.get("shift_days")
    return sorted({d for d in days if isinstance(d, str)}) if isinstance(days, list) else []


def shift_streak(state: dict) -> int:
    """Days in a row with a completed shift, ending today (or yesterday, if today is still open)."""
    days, day, n = set(shift_days(state)), today(), 0
    if day.isoformat() not in days:
        day -= datetime.timedelta(days=1)
    while day.isoformat() in days:
        n, day = n + 1, day - datetime.timedelta(days=1)
    return n


# ---------- cases and state ----------

BLUNT = (" A line added by Records: this note was written on an earlier copy of the records. On the copy this "
         "machine holds, the trap it describes may not show.")


def load_cases() -> dict:
    cases = {}
    for meta in sorted((ROOT / ".gm").glob("[0-9][0-9][0-9].json")):
        c = json.loads(meta.read_text(encoding="utf-8"))
        files = list((ROOT / "cases").glob(f"{c['id']}-*.md"))
        if files and (ROOT / ".gm" / f"{c['id']}.sql").is_file():
            c["file"] = files[0]
            cases[c["id"]] = c
    # records may be changed or replaced, and a case they no longer support is set aside (check.py says
    # which, and why). It stays in the list: a case already closed keeps counting whatever happens to it.
    found = check.health()
    for cid, why in check.withheld(found).items():
        if cid in cases:
            cases[cid]["withheld"] = why
    # a case can stay playable while its trap no longer shows on these records: the debrief then says so
    for c in cases.values():
        if check.blunt(found, c["id"]):
            c["debrief"] += BLUNT
    # desk requests ("desk": true) are small first folders: dealt before the rest of their level
    return dict(sorted(cases.items(), key=lambda kv: (not kv[1].get("desk"), kv[0])))


# Badges are stored by name. A badge that was renamed is listed here once, old name -> new name, and every
# save is read through it, so an old save (or the other computer's) shows the name the game uses today.
RENAMED_BADGES = {"Ghost Hunter": "Roll Caller", "Zero Skeptic": "Zero Sceptic"}


def current_badges(names) -> list:
    """The badges under today's names, in the order earned, each one once."""
    out = []
    for b in names or []:
        b = RENAMED_BADGES.get(b, b) if isinstance(b, str) else b
        if b not in out:
            out.append(b)
    return out


def load_state() -> dict:
    fresh = {"cases": {}, "badges": [], "log": []}
    moved = saves.migrate() or saves.recover()   # saves used to sit beside the game; once, they move to save/
    if moved:
        print(moved)
    path = saves.state_path()
    if not path.is_file():
        return fresh
    try:
        state = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(state, dict) or not all(
                isinstance(state.get(k, kind()), kind) for k, kind in (("cases", dict), ("badges", list), ("log", list))):
            raise TypeError("not a save")
        state = {**fresh, **state}
        state["badges"] = current_badges(state["badges"])
        return state
    except (json.JSONDecodeError, UnicodeError, TypeError, OSError):
        try:
            aside = saves.free_name(path.with_suffix(".json.damaged"))
            path.replace(aside)
            print(f"{saves.shown(path)} could not be read. It was set aside as {aside.name}; starting fresh.")
        except OSError:
            print(f"{saves.shown(path)} could not be read; starting fresh.")
        return fresh


def rec(state: dict, cid: str) -> dict:
    return state["cases"].setdefault(
        cid, {"status": "open", "attempts": 0, "hints": 0, "xp": 0, "date": None}
    )


def status(state: dict, cid: str) -> str:
    return state["cases"].get(cid, {}).get("status", "open")


def done(state: dict, cid: str) -> bool:
    return status(state, cid) in ("solved", "revealed")


def total_xp(state: dict) -> int:
    return sum(c["xp"] for c in state["cases"].values()) + state.get("bonus_xp", 0)


def streak(state: dict) -> int:
    """Consecutive hint-free solves, most recent first."""
    n = 0
    for cid in reversed(state["log"]):
        c = state["cases"][cid]
        if c["status"] == "solved" and c["hints"] == 0:
            n += 1
        else:
            break
    return n


def away(state: dict, c: dict) -> bool:
    """Withheld and still open: today's records cannot support this case, so it is not dealt, not
    judged and not waited for. A case closed before it was withheld is simply closed."""
    return bool(c.get("withheld")) and not done(state, c["id"])


WITHHELD = ("Case {id} is with Records for re-filing: the records that arrived on this machine no longer "
            "support it. Nothing is lost, and nothing waits on it. It comes back when the records do.")


def level(state: dict, cases: dict) -> int:
    """You move up once a level's boss is closed (solved, or revealed for 0 XP).

    If the boss is withheld, the floor is passed at the moment the boss would have unlocked: nobody is kept on
    a floor by a folder that cannot be opened. Work already closed on a higher floor also counts, so a boss
    that returns after a later change never sends anyone back down."""
    lvl = 0
    top = max((c["level"] for c in cases.values()), default=-1)
    while lvl <= top:
        here = [c for c in cases.values() if c["level"] == lvl]
        bosses = [c for c in here if c["boss"]]
        if any(done(state, c["id"]) for c in bosses):
            pass
        elif any(done(state, c["id"]) for c in cases.values() if c["level"] > lvl):
            pass
        elif boss_away(state, cases, lvl) and boss_unlocked(state, cases, lvl):
            pass
        else:
            break
        lvl += 1
    return lvl


def boss_away(state: dict, cases: dict, lvl: int) -> bool:
    """This level has a boss, and it is withheld."""
    bosses = [c for c in cases.values() if c["level"] == lvl and c["boss"]]
    return bool(bosses) and all(away(state, c) for c in bosses)


def boss_unlocked(state: dict, cases: dict, lvl: int) -> bool:
    # desk requests never count towards the boss, in either direction; nor does a case that is withheld
    regular = [c["id"] for c in cases.values() if c["level"] == lvl and not c["boss"] and not c.get("desk")
               and not away(state, c)]
    if all(done(state, cid) for cid in regular):
        return True
    recent = [cid for cid in state["log"] if cid in regular][-2:]
    return len(recent) == 2 and all(
        status(state, cid) == "solved" and state["cases"][cid]["hints"] == 0 for cid in recent
    )


def open_case(state: dict, cases: dict):
    lvl = level(state, cases)
    here = [c for c in cases.values() if c["level"] == lvl]
    here = [c for c in here if not away(state, c)]
    bosses = [c for c in here if c["boss"] and not done(state, c["id"])]
    if bosses and boss_unlocked(state, cases, lvl):
        return bosses[0]
    # desk requests are dealt only to someone who has not closed a regular case on this level yet;
    # after that they stay on the board (CASE <number>) and are never dealt as leftovers
    started = any(done(state, c["id"]) for c in here if not c.get("desk"))
    for c in here:
        if not c["boss"] and not done(state, c["id"]) and not (c.get("desk") and started):
            return c
    if bosses:
        return bosses[0]
    # this level is finished: offer cases left behind on lower levels
    for c in cases.values():
        if c["level"] < lvl and not c.get("desk") and not done(state, c["id"]) and not away(state, c):
            return c
    return None


def save(state: dict, cases: dict) -> None:
    path = saves.state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=1), encoding="utf-8", newline="\n")   # the same bytes on every system
    tmp.replace(path)
    lvl = level(state, cases)
    out = [
        "# Progress",
        "",
        "Written by `play.py`. Don't edit by hand.",
        "",
        f"**Rank:** {RANKS[min(lvl, 5)]} (level {lvl}) · **XP:** {total_xp(state)} · "
        f"**Streak:** {streak(state)} · **Badges:** {', '.join(state['badges']) or 'none yet'}",
        "",
        "| Case | Level | Date | Attempts | Hints | XP | Result |",
        "|---|---|---|---|---|---|---|",
    ]
    for cid in sorted(state["cases"]):
        c, meta = state["cases"][cid], cases.get(cid, {})
        out.append(
            f"| {cid} {meta.get('title', '')} | {meta.get('level', '')} | {c['date'] or ''} | "
            f"{c['attempts']} | {c['hints']} | {c['xp']} | {c['status']} |"
        )
    (path.parent / "PROGRESS.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


# ---------- commands ----------

def pick(state, cases, arg):
    if arg:
        cid = arg.zfill(3)
        if cid not in cases:
            sys.exit(f"There is no case {cid}.")
        if cases[cid]["level"] > level(state, cases):
            sys.exit(f"Case {cid} is locked. Beat the level {level(state, cases)} boss first.")
        if away(state, cases[cid]):
            sys.exit(WITHHELD.format(id=cid))
        return cases[cid]
    c = open_case(state, cases)
    if c is None:
        sys.exit(finale(state, cases))
    return c


def finale(state, cases) -> str:
    lvl = level(state, cases)
    return (
        f"You've cleared every prepared case. Rank: {RANKS[min(lvl, 5)]}, {total_xp(state)} XP.\n"
        "What is left is played live: open briefs, where you propose the question and\n"
        "Claude plays the sceptical reviewer. Open this folder in Claude Code and say \"next case\".\n"
        "Without Claude, the terminal stays open: ask the records a question of your own, then try\n"
        "to prove your answer wrong a second way."
    )


def cmd_status(state, cases, _):
    lvl = level(state, cases)
    print(LINE)
    print(f"  {RANKS[min(lvl, 5)]}  ·  level {lvl}  ·  {total_xp(state)} XP  ·  streak {streak(state)}")
    print(f"  Badges: {', '.join(state['badges']) or 'none yet'}")
    print(LINE)
    c = open_case(state, cases)
    if c is None:
        print(finale(state, cases))
        return
    tag = "BOSS CASE" if c["boss"] else "Open case"
    print(f"  {tag}: {c['id']} {c['title']}")
    if boss_away(state, cases, lvl):
        print("  This level's boss is with Records for re-filing. Two solves in a row without hints move you up instead.")
    elif not c["boss"] and not c.get("desk") and not boss_unlocked(state, cases, lvl):
        print("  Two solves in a row without hints unlock this level's boss.")
    print(f"\n  Read it:   uv run play.py case\n  Answer in: save/answers/{c['id']}.sql\n  Check it:  uv run play.py check")


def cmd_case(state, cases, arg):
    c = pick(state, cases, arg)
    print(c["file"].read_text(encoding="utf-8"))
    used = state["cases"].get(c["id"], {}).get("hints", 0)
    for i in range(used):
        print(f"Hint {i + 1}: {c['hints'][i]}\n")


def submit(state, cases, c, answer: Path) -> dict:
    """Judge an answer file, score it, save. Raises duckdb.Error if it does not run."""
    cid = c["id"]
    verdict = judge(cid, answer)
    out = {"verdict": verdict, "closed": done(state, cid), "xp": 0, "notes": [], "earned": [], "promoted": None}
    if out["closed"]:
        return out
    r = rec(state, cid)
    r["attempts"] += 1
    if verdict != "CORRECT":
        save(state, cases)
        return out

    before = level(state, cases)
    xp = BASE_XP * (2 if c["boss"] else 1)
    notes = [f"+{xp} solved" + (" (boss, double)" if c["boss"] else "")]
    if r["attempts"] == 1:
        xp += FIRST_TRY_XP
        notes.append(f"+{FIRST_TRY_XP} first try")
    cost = sum(HINT_COST[: r["hints"]])
    if cost:
        xp -= cost
        notes.append(f"-{cost} hints")
    r.update(status="solved", date=today().isoformat())
    state["log"].append(cid)
    s = streak(state)
    if s >= 3:
        xp += STREAK_XP
        notes.append(f"+{STREAK_XP} streak of {s}")
    r["xp"] = max(xp, 0)

    earned = []
    if c.get("badge") and c["badge"] not in state["badges"]:
        earned.append((c["badge"], c.get("badge_reason", "")))
    last3 = state["log"][-3:]
    if len(last3) == 3 and all(state["cases"][x]["attempts"] == 1 and state["cases"][x]["status"] == "solved" for x in last3):
        if "First Try" not in state["badges"]:
            earned.append(("First Try", "Three cases in a row solved on the first submission."))
    state["badges"] += [b for b, _ in earned]
    save(state, cases)
    after = level(state, cases)
    out.update(xp=r["xp"], notes=notes, earned=earned, promoted=after if after > before else None)
    return out


def cmd_check(state, cases, arg):
    c = pick(state, cases, arg)
    cid = c["id"]
    answer = saves.answers_dir() / f"{cid}.sql"
    if not answer.is_file() or not answer.read_text(encoding="utf-8").strip():
        sys.exit(f"No answer yet: write your query in {saves.shown(answer)}")
    try:
        res = submit(state, cases, c, answer)
    except duckdb.Error as e:
        sys.exit(f"Your query did not run:\n{e}")
    if res["closed"]:
        print(f"Case {cid} (already closed, no XP): {res['verdict']}")
        return
    if res["verdict"] != "CORRECT":
        print(f"Case {cid}: {res['verdict']}")
        print("No XP lost for trying. Stuck? uv run play.py hint")
        return
    print(LINE)
    print(f"  Case {cid}: CORRECT   {res['xp']} XP  ({', '.join(res['notes'])})")
    for badge, why in res["earned"]:
        print(f"  Badge earned: {badge}. {why}")
    print(LINE)
    print(f"\nDebrief\n{c['debrief']}\n")
    if res["promoted"] is not None:
        print(f"PROMOTED: you are now {RANKS[min(res['promoted'], 5)]} (level {res['promoted']}).\n")
    nxt = open_case(state, cases)
    if nxt:
        print(f"Next up: {'BOSS CASE ' if nxt['boss'] else ''}{nxt['id']} {nxt['title']}  (uv run play.py case)")
    else:
        print(finale(state, cases))
    print(f"Total: {total_xp(state)} XP. For a colleague's review of your query, ask Claude: \"review {cid}\".")


def cmd_hint(state, cases, arg):
    c = pick(state, cases, arg)
    if done(state, c["id"]):
        sys.exit("That case is closed.")
    r = rec(state, c["id"])
    if r["hints"] >= 3:
        print("No hints left. Here they are again:\n")
    else:
        r["hints"] += 1
        save(state, cases)
        print(f"Hint {r['hints']} of 3 bought for {HINT_COST[r['hints'] - 1]} XP (comes off this case's reward).\n")
    for i in range(r["hints"]):
        print(f"Hint {i + 1}: {c['hints'][i]}\n")


def cmd_solution(state, cases, arg):
    c = pick(state, cases, arg)
    cid = c["id"]
    if not done(state, cid):
        if input(f"Give up on case {cid}? 0 XP and your streak resets. Type yes: ").strip().lower() != "yes":
            sys.exit("Good. Back to it.")
        rec(state, cid).update(status="revealed", date=today().isoformat())
        state["log"].append(cid)
        save(state, cases)
    print((ROOT / ".gm" / f"{cid}.sql").read_text(encoding="utf-8"))
    print(f"\nDebrief\n{c['debrief']}")


def cmd_list(state, cases, _):
    lvl = level(state, cases)
    for n in sorted({c["level"] for c in cases.values()}):
        print(f"\nLevel {n} · {RANKS[n]}")
        for c in (c for c in cases.values() if c["level"] == n):
            if n > lvl:
                print(f"  {c['id']}  locked")
                continue
            st = state["cases"].get(c["id"])
            mark = {"solved": f"solved, {st['xp']} XP", "revealed": "revealed"}.get(st["status"], "open") if st else "open"
            if away(state, c):
                mark = "with Records for re-filing"
            print(f"  {c['id']}  {'BOSS ' if c['boss'] else ''}{c['title']}  [{mark}]")
    print("\nAfter the last floor, open briefs are played live with Claude.")


def merge_states(mine: dict, theirs: dict) -> dict:
    """Union of two progress files by case id; the more advanced record wins."""
    rank = {"open": 0, "revealed": 1, "solved": 2}
    def score(r):
        return (rank.get(r.get("status"), 0), r.get("xp", 0), r.get("hints", 0), r.get("attempts", 0))
    cases = dict(theirs.get("cases", {}))
    for cid, r in mine.get("cases", {}).items():
        if cid not in cases or score(r) >= score(cases[cid]):
            cases[cid] = r
    log = [c for c in theirs.get("log", [])]
    log += [c for c in mine.get("log", []) if c not in log]
    log = [c for c in log if cases.get(c, {}).get("status") in ("solved", "revealed")]
    badges = current_badges(list(theirs.get("badges", [])) + list(mine.get("badges", [])))
    drills = sorted(set(theirs.get("drills", [])) | set(mine.get("drills", [])))
    out = {**theirs, **mine, "cases": cases, "log": log, "badges": badges}
    if drills:
        out.update(drills=drills, bonus_xp=len(drills) * DRILL_XP)
    for k in ("stars", "slips"):                 # per lesson: the better record wins
        both = {**theirs.get(k, {}), **mine.get(k, {})}
        for key in both:
            vals = [s[k][key] for s in (mine, theirs) if key in s.get(k, {})]
            both[key] = max(vals) if k == "stars" else min(vals)
        if both:
            out[k] = both
    for k in ("best_combo", "puzzles"):
        if k in mine or k in theirs:
            out[k] = max(mine.get(k, 0), theirs.get(k, 0))
    for k in ("items", "autographs"):
        both = list(theirs.get(k, []))
        both += [i for i in mine.get(k, []) if i not in both]
        if both:
            out[k] = both
    if "done" in (mine.get("tutorial"), theirs.get("tutorial")):
        out["tutorial"] = "done"
    # spaced review, per drill: the latest answer wins; on the same day, the more cautious record
    def recent(m):
        return (str(m.get("last", "")), -int(m.get("step", 0)), int(m.get("slips", 0)))
    memory = {}
    for side in (theirs, mine):
        got = side.get("memory")
        for did, m in (got.items() if isinstance(got, dict) else ()):
            if isinstance(m, dict) and (did not in memory or recent(m) > recent(memory[did])):
                memory[did] = m
    if memory:
        out["memory"] = {did: memory[did] for did in sorted(memory)}
    if "recalls" in mine or "recalls" in theirs:
        out["recalls"] = max(mine.get("recalls", 0), theirs.get("recalls", 0))
    warmed = max(str(mine.get("warmed") or ""), str(theirs.get("warmed") or ""))
    if warmed:
        out["warmed"] = warmed
    days = sorted(set(shift_days(mine)) | set(shift_days(theirs)))
    if days:
        out["shift_days"] = days
    # today's card: the later day wins; the same day keeps one card and every tick from both
    cards = [s["shift"] for s in (mine, theirs) if isinstance(s.get("shift"), dict)]
    if cards:
        day = max(str(c.get("date", "")) for c in cards)
        same = [c for c in cards if str(c.get("date", "")) == day]
        keep = max(same, key=lambda c: json.dumps(c.get("items", []), sort_keys=True))
        ticks = sorted({k for c in same for k in c.get("done", []) if isinstance(k, str)})
        out["shift"] = {**keep, "done": ticks, "over": any(c.get("over") for c in same)}
    return out


NO_REMOTE = [
    "Your save is kept on this computer, in save/, and was just committed there. Nothing leaves the building.",
    "To carry it between computers, give it a private repository of your own, for example:",
    "    gh repo create basement-save --private",
    "    uv run play.py sync --to <its address>      (the same line on each computer)",
]


def sync(state, cases, to=None) -> list:
    """Commit the save and, if it has a repository to go to, merge with it and push.

    Returns the lines to show the player. Raises saves.SyncError (its text is for the player);
    the save on this computer is then as it was, or already merged with what was fetched.
    """
    def merge(remote):
        park = [cid for cid, r in remote.get("cases", {}).items()       # solved elsewhere: that answer is kept
                if isinstance(r, dict) and r.get("status") == "solved" and status(state, cid) != "solved"]
        try:
            merged = merge_states(state, remote)
        except (AttributeError, TypeError, ValueError, KeyError):         # not a save this game can read: mine stands
            return []
        state.clear()
        state.update(merged)
        save(state, cases)
        return park

    res = saves.sync(to, lambda: save(state, cases), merge, lambda: f"Save: {total_xp(state)} XP")
    if res["mode"] == "local":
        return list(NO_REMOTE)
    lines = []
    if res["mode"] == "first":
        lines.append("Connected. Your save is now in your repository; SYNC keeps the two in step.")
    elif res["joined"]:
        lines.append("Connected. The save found there and the one here are now one.")
    else:
        lines.append("Synced.")
    for cid, draft in res["parked"]:
        lines.append(f"Case {cid} was solved on the other computer: that answer was kept, yours is in save/answers/{draft}.")
    return lines


def cmd_sync(state, cases, to=None):
    try:
        print("\n".join(sync(state, cases, to)))
    except saves.SyncError as e:
        sys.exit(str(e))


COMMANDS = {
    "status": cmd_status, "case": cmd_case, "check": cmd_check, "hint": cmd_hint,
    "solution": cmd_solution, "list": cmd_list, "sync": cmd_sync,
}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    name = args[0] if args else "status"
    if name not in COMMANDS:
        sys.exit(__doc__)
    build_db.ensure()
    check.health(say=print)
    arg = args[1] if len(args) > 1 else None
    if name == "sync":
        rest = args[1:]
        if rest and rest[0] in ("--to", "to"):
            if len(rest) != 2:
                sys.exit("Usage: uv run play.py sync --to <the address of your private repository>")
            arg = rest[1]
        elif rest:
            sys.exit("Usage: uv run play.py sync   or   uv run play.py sync --to <the address of your private repository>")
    COMMANDS[name](load_state(), load_cases(), arg)


if __name__ == "__main__":
    main()
