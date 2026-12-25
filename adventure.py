"""SELECT * FROM BASEMENT: a text adventure in SQL.

Run it in its own window: double-click PLAY.cmd (Windows) or run ./play.sh.
Or from a terminal: uv run adventure.py
"""
import datetime
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
from pathlib import Path

import duckdb

import build_db
import check
import drift
import play
import portraits
import regulars
from check import key, leash, norm, read_sql_file, rows_equal, timed
from lessons import DRILLS, EVERY, LESSONS

# LESSONS and DRILLS hold only the drills that stand on today's records; EVERY is the course as written
ALL_IDS = [d.get("id") or f"{li + 1}.{di + 1}" for li, drills in enumerate(EVERY) for di, d in enumerate(drills)]
LOCKS = [drills[-1] for drills in EVERY]         # a lesson's lock: its stars and slips are filed under this drill's id

try:
    from lessons import CASE_LESSONS
except ImportError:
    CASE_LESSONS = {}
try:
    import world
except Exception:  # the game runs without its scenery
    world = None
try:
    import companion as star
except Exception:  # or without its assistant
    star = None

ROOT = Path(__file__).parent
TTY = sys.stdout.isatty()
X = "\033[0m"
R = "\033[91m"
THEMES = {  # name: (normal, bright, accent, dim)
    "green": ("\033[32m", "\033[92m", "\033[93m", "\033[2;32m"),
    "amber": ("\033[33m", "\033[93m", "\033[97m", "\033[2;33m"),
    "white": ("\033[37m", "\033[97m", "\033[96m", "\033[90m"),
    "blue": ("\033[36m", "\033[96m", "\033[93m", "\033[2;36m"),
}
G, B, A, D = THEMES["green"]


def half_blocks(rows):
    """Two rows of dots to a line of text: the upper half-block takes the letter colour, the lower the background."""
    shade = {1: G, 2: B, 3: A}
    out = []
    for up, low in zip(rows[::2], rows[1::2]):
        line, last = "", ""
        for t, b in zip(up, low):
            if not t:
                look, mark = shade.get(b, ""), "▄" if b else " "
            else:
                look, mark = shade[t], "█" if t == b else "▀"
                if b and b != t:
                    look += re.sub(r"\d+", lambda m: str(int(m[0]) + 10), shade[b])
            if look != last:
                line, last = line + X + look, look
            line += mark
        out.append(line + X)
    return out


def set_theme(name):
    global G, B, A, D
    G, B, A, D = THEMES[name]


TUNES = {
    "boot": [(523, 70), (659, 70), (784, 110)],
    "right": [(659, 90), (784, 90), (1047, 180)],
    "wrong": [(220, 140), (165, 220)],
    "drill": [(880, 60), (1175, 90)],
    "promote": [(523, 90), (659, 90), (784, 90), (1047, 110), (784, 70), (1047, 260)],
    "badge": [(988, 70), (1319, 200)],
    "combo": [(784, 50), (988, 50), (1175, 50), (1568, 120)],
    "lock": [(300, 40), (340, 40), (380, 40), (1319, 160)],
}
SQL_WORDS = {"select", "with", "from", "show", "summarize", "explain", "pragma", "values", "table"}
WIDTH = max(60, min(92, shutil.get_terminal_size((100, 40)).columns - 4))

FLOORS = [
    ("GROUND FLOOR", "THE REGISTRY",
     "A long room of grey filing cabinets and one humming terminal: yours. The "
     "carpet is the colour of old tea. A pneumatic tube by the desk delivers "
     "requests from upstairs. The lift is at the north end; your badge does not "
     "open it yet."),
    ("FIRST FLOOR", "THE ANALYSTS' POOL",
     "Rows of desks under strip lights. Every desk has two ledgers on it and "
     "nobody is sure they agree. A whiteboard reads: COUNT WHAT YOU MEAN. The "
     "lift waits to the north."),
    ("SECOND FLOOR", "THE CLOCK ROOM",
     "Calendars cover every wall, some of them for years that have not happened "
     "yet. A dozen clocks tick slightly out of step. People here ask what came "
     "first, and how long it took."),
    ("THIRD FLOOR", "THE ARCHIVE",
     "Shelves run back into the dark. Boxes are labelled twice, differently. "
     "Somewhere a family tree of index cards is missing half its parents. A "
     "magnifying glass lies on the desk."),
    ("ROOFTOP", "THE DRAWING OFFICE",
     "Wind, sky, and a drafting table. Up here they do not ask for answers. "
     "They ask how else the cabinets downstairs could be built."),
]

NAME = "SELECT * FROM BASEMENT"

# the title's letters: seven pixels by seven, after the character sets of the home computers of the
# time (the shapes follow Press Start 2P by CodeMan38, SIL Open Font License)
GLYPHS = {
    "S": ".#####. ##...## ##..... .#####. .....## ##...## .#####.",
    "E": "####### ##..... ##..... ######. ##..... ##..... #######",
    "L": ".##.... .##.... .##.... .##.... .##.... .##.... .######",
    "C": "..####. .##..## ##..... ##..... ##..... .##..## ..####.",
    "T": ".###### ...##.. ...##.. ...##.. ...##.. ...##.. ...##..",
    "F": "####### ##..... ##..... ######. ##..... ##..... ##.....",
    "R": "######. ##...## ##...## ##..### #####.. ##.###. ##..###",
    "O": ".#####. ##...## ##...## ##...## ##...## ##...## .#####.",
    "M": "##...## ###.### ####### ##.#.## ##.#.## ##...## ##...##",
    "B": "######. ##...## ##...## ######. ##...## ##...## ######.",
    "A": "..###.. .##.##. ##...## ##...## ####### ##...## ##...##",
    "N": "##...## ###..## ####.## ##.#### ##..### ##...## ##...##",
    "*": "....... .##.##. ..###.. ####### ..###.. .##.##. .......",
}


def title_art(columns: int, under=()) -> str:
    """The title for a screen `columns` wide, with the (text, colour) lines of `under`: SELECT * FROM on one
    line and BASEMENT going down the stairs, the same in a narrower drawing, or plain letters where neither
    fits. Two pixels share a character cell, as half blocks, so that a pixel is about square."""
    for words, gap in ((((0, 0, "SELECT"), (50, 0, "*"), (60, 0, "FROM")), 5),
                       (((0, 0, "SELECT"), (54, 0, "*"), (0, 9, "FROM")), 1)):
        width, stairs = 8 * (7 + gap) - gap, words[-1][1] + 9
        if width + 3 > columns:
            continue
        pixels = {}

        def draw(x, y, letter, colour):
            for dy, row in enumerate(GLYPHS[letter].split()):
                pixels.update({(x + dx, y + dy): colour for dx, dot in enumerate(row) if dot == "#"})

        for x, y, word in words:
            for n, letter in enumerate(word):
                draw(x + 8 * n, y, letter, A if letter == "*" else G)
        for n, letter in enumerate("BASEMENT"):
            x, y = n * (7 + gap), stairs + 2 * n
            draw(x, y, letter, B)
            pixels.update({(x + dx, y + 8): D for dx in range(-1 if n else 0, 7 + gap if n < 7 else 7)})
            if n:
                pixels.update({(x - 1, y + 7): D})
        rows = []
        for y in range(0, stairs + 2 * 7 + 9, 2):
            row, last = " ", None
            for x in range(width):
                top, low = pixels.get((x, y)), pixels.get((x, y + 1))
                colour = top or low
                if colour and colour != last:
                    row, last = row + X + colour, colour
                row += "█" if top and low else "▀" if top else "▄" if low else " "
            rows.append(row.rstrip() + X)
        # the space under the stairs takes the last lines, where they fit
        room = 5 * (7 + gap) - 3
        if all(len(text) <= room for text, _ in under):
            for n, (text, colour) in enumerate(reversed(under)):
                row = rows[-1 - n]
                bare = re.sub(r"\033\[[0-9;]*m", "", row)
                lead = len(bare) - len(bare.lstrip())
                rows[-1 - n] = " " + colour + text + X + " " * (lead - 1 - len(text)) + row.lstrip(" ")
        else:
            rows += [""] + [" " + colour + text + X for text, colour in under]
        return "\n" + "\n".join(rows) + "\n"
    return "\n".join(["", f" {B}{NAME}{X}"] + [f" {colour}{text}{X}" for text, colour in under]) + "\n"


STANDING = ("An invented investment house, with invented records, about countries you will not find in any atlas "
            "but ours. It is all made up, for learning SQL.")

ABOUT = (
    "The building is invented. So is everything filed in it: the countries, the regions, the firms, the "
    "ventures, the staff, the visitors and every amount were made up for this game (make_records.py writes them). The money "
    "is the voltine, a hundred sparks to one. The records run from 1975 to 1986.\n\n"
    "There is no such investment house. No real company and no real country is described here, and nobody has "
    "reviewed, sponsored or endorsed the game. It is made for learning SQL. Any likeness is an accident, and "
    "nothing in the building is investment advice, least of all the digital sundial.\n\n"
    "The title is a query, and it does not run. The basement is a room, not a cabinet.\n\n"
    "Made by Alejandro González-Caro. Share it, change it, build on it: with credit, and not commercially. "
    "The terms are in LICENSE.\n"
)


def reflow(text: str) -> list:
    """A case file as whole paragraphs, one per item. The files break their lines for an editor; the screen has
    a width of its own, and wrapping each line by itself leaves scraps. A line that opens a quotation, a list
    item or a heading starts afresh; any other line carries on the one above it."""
    out = []
    for line in text.split("\n"):
        fresh = not line.strip() or re.match(r'#|\*|"|\d+\. |- ', line)
        if fresh or not out or not out[-1].strip() or out[-1].startswith(("#", "*")):
            out.append(line.rstrip())
        else:
            out[-1] += " " + line.strip()
    return out


HELP = """
 AT YOUR DESK
   LOOK              look around the room
   EXAMINE <thing>   look closely at something in it (or X <thing>)
   TALK              have a word with whoever runs this floor
   TALK TO <name>    or with one of the regulars, who run nothing
   AUTOGRAPHS        the ones who have signed your book
   MAP               the building, and where you are
   ATLAS             the countries in the records, on the wall map
   CASE              read the request on your desk again
   CASES             the case board: what is open, solved, locked
   STATUS            rank, XP, streak, badges
   SHIFT             today's card: a suggested quarter of an hour, with
                     ticks for what is done (or TODAY)

 AT THE TERMINAL
   TABLES            list the filing cabinets (tables)
   DESCRIBE <table>  what is in one of them
   PEEK <table>      a few of its records; PEEK <table> <column> shows
                     which values a column holds
   SELECT ...        any SQL. End it with a semicolon ; and it runs.
                     Long query? Press ENTER and keep typing on new lines.
   EDIT              open this case's answer file in an editor
   RUN               run the answer file

 IF SQL IS RUSTY
   TRAIN             down to the Training Room: short lessons from the
                     first SELECT onwards, each with a lock to open
   LESSONS           the lessons and how far you have got
   REVIEW            a warm-up: old drills that are due back on the board,
                     up to five (or three at random). WARMUP works too
   PUZZLE            a query in pieces: put the clauses back in order
   STAR              the terminal's assistant: help in three steps on the
                     drill in front of you.  STAR OFF mutes its remarks
   WHAT <word>       Star explains a SQL word (WHAT HAVING). WHAT lists them
   QUIZ              Star asks five quick questions on the words so far
   SHEET             every SQL pattern from the lessons on one page

 WHEN YOU THINK YOU HAVE IT
   SUBMIT            hand in the last query you ran
   HINT              buy a hint (15, 30, then 50 XP)
   GIVE UP           see the solution: 0 XP, streak broken

 HOUSEKEEPING
   SYNC              commit your save; send it to your own repository
   FAST              toggle the typewriter effect
   SOUND             toggle the beeps.   THEME green | amber | white | blue
   (keys)            UP/DOWN arrows recall earlier lines; TAB completes
                     table names, column names and SQL words
   CLS               clear the screen
   TUTORIAL          the Registrar's orientation, again
   ABOUT             what is invented here, and what is not
   QUIT              go home for the day
"""


# The orientation. Not a list of things to copy: every few steps the player has to read the
# screen, predict, mend something or decide. kinds: cmd (type a command), ask (answer from what
# is on screen), choice (A/B/C), sql (a query; "match" or "needs"+"shape" checks it), fix (a
# broken query is shown and run first), slip (a practice request: query, then SUBMIT).
TUTORIAL = [
    # ----- the room
    {"act": "THE ROOM", "kind": "cmd", "want": "cmd_look", "say":
        "A figure with a lanyard full of keys is waiting by your desk. \"I'm the Registrar. "
        "A quarter of an hour of orientation, then you're on your own. Everything here is done by "
        "typing a word and pressing ENTER. Start by getting your bearings.\"",
     "do": "Type LOOK"},
    {"act": "THE ROOM", "kind": "cmd", "want": "cmd_examine", "say":
        "\"Anything LOOK lists can be looked at closely. Requests from upstairs arrive through "
        "that brass tube by your desk; you may as well know what it looks like before it "
        "starts making noises at you.\"",
     "do": "Type EXAMINE tube"},
    {"act": "THE ROOM", "kind": "cmd", "want": "cmd_talk", "say":
        "\"Every floor has somebody who runs it, and they will usually say something useful "
        "if asked. On this floor that is me. Go on. I shall pretend we have not met.\"",
     "talk": "Three rules. Read the request twice. Look at the data before you trust it. And an "
             "empty field is not a zero. That is the whole induction. The rest is practice.",
     "do": "Type TALK"},
    # ----- the cabinets
    {"act": "THE CABINETS", "kind": "cmd", "want": "cmd_tables", "say":
        "\"To work. Those grey cabinets hold everything you will be asked about. In your trade "
        "they call a cabinet a TABLE. Ask the terminal which ones exist.\"",
     "do": "Type TABLES"},
    {"act": "THE CABINETS", "kind": "ask", "say":
        "\"Fourteen cabinets. Half this job is reading what is on the screen before typing "
        "anything else, so read it.\"",
     "ask": "Which cabinet holds the most records? Type its name",
     "answer_sql": "SELECT table_name FROM duckdb_tables() WHERE estimated_size = (SELECT MAX(estimated_size) FROM duckdb_tables())",
     "nudge": "Run your eye down the records column for the biggest number, then type the name beside it.",
     "ok": "The big ones are lists of labels. The cabinets people ask about are smaller."},
    {"act": "THE CABINETS", "kind": "cmd", "want": "cmd_describe", "say":
        "\"Each cabinet holds records (rows), and each record has the same labelled fields "
        "(columns). Before you query a cabinet, read its labels. Start with the firms "
        "that carry out the ventures.\"",
     "do": "Type DESCRIBE firms"},
    {"act": "THE CABINETS", "kind": "cmd", "want": "cmd_peek", "say":
        "\"A label tells you what a column is called, and one example. PEEK shows every value "
        "a column holds and how many records have each. It saves a great deal of guessing.\"",
     "assume": ["SELECT COUNT(*) > 0 FROM firms WHERE Type = 'Family'"],
     "line": r"\btype\b", "do": "Type PEEK firms Type"},
    {"act": "THE CABINETS", "kind": "ask", "say":
        "\"So those are the kinds of firm. Reading again.\"",
     "answer_sql": "SELECT COUNT(*) FROM firms WHERE Type = 'Family'",
     "assume": ["SELECT COUNT(*) > 0 FROM firms WHERE Type = 'Family'"],
     "ask": "From what is on the screen: how many firms are of Type Family? Type the number",
     "nudge": "It is in the table PEEK just printed, on the line that says Family.",
     "ok": "You will do that a hundred times a week: look before you count."},
    # ----- the terminal
    {"act": "THE TERMINAL", "kind": "sql", "shape": (5, 17), "match": "SELECT * FROM firms LIMIT 5", "say":
        "\"Now pull some records yourself. The oldest sentence in SQL: SELECT what you want, FROM "
        "the cabinet it lives in. A star means every column. LIMIT stops the terminal "
        "printing the whole drawer. The semicolon says you have finished talking.\"",
     "card": "SELECT * FROM firms LIMIT 5;",
     "do": "Type that query"},
    {"act": "THE TERMINAL", "kind": "choice", "say":
        "\"Before you type anything adventurous, a question. I ask everybody.\"",
     "ask": "One of these three the terminal will refuse to do. Which?",
     "options": ["SELECT * FROM firms LIMIT 5;", "DELETE FROM firms;", "DESCRIBE firms"],
     "answer": 1,
     "why": "The terminal reads and never writes. Nothing you type can damage a cabinet, so try things: a wrong query costs a beep and nothing else.",
     "why_not": {"A": "You ran that one a moment ago and the building is still standing.",
                 "C": "DESCRIBE only reads the labels. It has never hurt anybody."}},
    {"act": "THE TERMINAL", "kind": "sql", "shape": (5, 2), "needs": ["shortname", "country"],
     "match": "SELECT ShortName, Country FROM firms LIMIT 5", "say":
        "\"Every column is rarely what anyone asked for. Name the columns you want, with "
        "commas between them, and you get those and nothing else, in that order. Nothing to copy "
        "this time, only the pattern. The up arrow brings back your last line, if you would "
        "rather edit than retype.\"",
     "card": "SELECT column, column FROM cabinet LIMIT 5;",
     "do": "Show the ShortName and the Country of five firms",
     "nudge": "SELECT ShortName, Country FROM firms LIMIT 5;  Two names, a comma between them, five records."},
    {"act": "THE TERMINAL", "kind": "fix", "match": "SELECT ShortName FROM firms WHERE Type = 'Chain'", "say":
        "\"You rarely want every record either. WHERE keeps only the records that pass a test, "
        "and text goes in single quotes. My predecessor left this on the terminal. It is meant "
        "to list the Chain firms.\"",
     "broken": "SELECT ShortName FROM firms WHERE Type = 'chain';",
     "after": "\"It runs. It finds nobody. That is the commonest way to be wrong in this building: "
              "no error, no beep, simply the wrong answer. PEEK showed you how the cabinet "
              "spells that word.\"",
     "do": "Type a version that finds them",
     "nudge": "Text must match exactly, capitals included: 'Chain', as PEEK printed it."},
    # ----- the tube
    {"act": "THE TUBE", "kind": "slip", "match": "SELECT COUNT(*) FROM firms", "say":
        "The tube rattles and drops a practice slip on your desk: \"How many firms are in "
        "the firms cabinet? One number.\" The Registrar nods at it. \"That is how real "
        "requests arrive. You query until the result on screen is your answer, then you "
        "SUBMIT it up the tube. COUNT(*) counts records.\"",
     "card": "SELECT COUNT(*) FROM firms;",
     "do": "Run that query, then type SUBMIT"},
    {"act": "THE TUBE", "kind": "slip", "meet": True, "match": "SELECT COUNT(*) FROM firms WHERE Size = 'Large'",
     "assume": ["SELECT COUNT(*) > 0 FROM firms WHERE Size = 'Large'"], "say":
        "A second slip: \"How many firms have the Size Large? One number.\" "
        "\"Nothing to copy,\" says the Registrar. \"You have seen both halves: COUNT(*) and WHERE. "
        "If you get stuck, the terminal has an assistant. I apologise for it in advance.\"",
     "do": "Work it out, run it, then SUBMIT. Type STAR if you are stuck",
     "zero": "It counted nobody, which is the predecessor's mistake again. Text must be spelt exactly as the cabinet spells it, capitals included. PEEK firms Size shows how.",
     "nudge": "Count the records, but only those that pass a test on Size. Type STAR for more."},
    {"act": "THE BUILDING", "kind": "cmd", "want": "cmd_map", "say":
        "\"Last thing. This building has more floors than your badge opens. You go up by "
        "closing a floor's priority folder; you go down, to the Training Room, whenever you like.\"",
     "do": "Type MAP"},
]

TUTORIAL_END = """ "That is the induction. Now, be honest with me: how rusty are you?"

   TRAIN     takes the stairs down to the Training Room: short lessons
             from the first SELECT onwards: quick questions, gaps to
             fill, broken queries to fix, a lock to open each time.
             Start here if SQL is a distant memory.
   CASE      reads the request on your desk and starts real work.
             Real cases never say which cabinet to open, and every
             one has a trap in it.

 "You can go down and come back up whenever you like. SHEET prints
  the patterns from every lesson. HELP lists everything else."

 The Registrar unhooks a key from the lanyard and leaves it on your
 desk. It is labelled BASEMENT.
"""

BASEMENT = ("BASEMENT", "THE TRAINING ROOM",
            "A low room that smells of chalk. One terminal, one blackboard, and a "
            "practice set of the same filing cabinets as upstairs. Nothing counts "
            "against you down here. The stairs up are behind you.")

TRAIN_HELP = """
 IN THE TRAINING ROOM
   (any SQL)   run it, look at the result
   SUBMIT      hand in the last result for the current drill
   HINT        a free pointer
   A / B / C   answer a WHAT DO YOU THINK question
   (a word)    fill a gap, or try an answer on a lock
   ANSWER      show a query that works (then type it yourself)
   LESSON      the blackboard again: explanation, pattern, drill
   LESSONS     all the lessons and your progress
   LESSON 4    jump to lesson 4
   NEXT        pass over this drill for now
   PUZZLE      a query in pieces to put back in order
   WARMUP      old drills that are due back.   SHIFT   today's card
   STAR        the assistant: help in three steps, without the answer
   WHAT <word> what a SQL word means.   QUIZ   five quick questions
   PEEK <table> <column>   what values a column holds
   TALK        ask the Chalk Keeper.   EXAMINE <thing>   look closely
   TALK TO <name>   somebody who should not be here.   AUTOGRAPHS
   SHEET       every pattern on one page
   UP          back upstairs to your desk and the real cases
"""


NUMBERS = "no one two three four five six seven eight nine ten eleven twelve".split()


def count(n, noun):
    """count(3, "old one") -> "three old ones"."""
    return f"{NUMBERS[n] if 0 <= n < len(NUMBERS) else n} {noun}{'' if n == 1 else 's'}"


BLOCKED = {"copy", "export", "attach", "install", "load", "insert", "update", "delete", "drop", "create", "alter", "set"}
SQL_STARTS = SQL_WORDS | {"pivot", "unpivot", "call"}


def settle_course():
    """The records can be made afresh, so some drills and orientation steps may not stand on them.
    Take those drills out of LESSONS and DRILLS (EVERY keeps the course as written) and return
    (ids of the drills set aside, indexes of the orientation steps to pass over)."""
    found = check.health()
    off = set(found.get("drills", {}))
    for lesson, drills in zip(LESSONS, EVERY):
        lesson["drills"][:] = [d for d in drills if d.get("id") not in off]
    DRILLS[:] = [(li, di) for li, lesson in enumerate(LESSONS) for di in range(len(lesson["drills"]))]
    return off, {int(k) - 1 for k in found.get("steps", {}) if str(k).isdigit()}


class Game:
    def __init__(self):
        self.cases = play.load_cases()
        self.state = play.load_state()
        self.con = leash(duckdb.connect(str(build_db.DB), read_only=True))
        try:  # the terminal can read the cabinets and nothing else: no files, no settings
            self.con.execute("SET enable_external_access = false")
            self.con.execute("SET lock_configuration = true")
        except duckdb.Error:
            pass
        self.off, self.off_steps = settle_course()
        self.views = {}          # drills, lessons and steps with today's figures filled in
        self.chosen = None
        self.seen = self.stamp()
        self.review = None
        self.review_total = self.review_held = self.review_answered = 0
        self.offer = False       # a warm-up was offered on the last screen: YES or NO answers it
        self.offer_off = False   # declined: no more offers this session
        self.shaky_now = set()   # drills slipped on since they were last answered
        self.told_kept = False
        self.puzzle = None
        self.quiz = None
        self.star_step = {}      # drill id -> how far Star's help has gone
        self.star_seen = set()   # one-off remarks already made this session
        self.combo = 0
        self.quiet = 0           # commands since the last ambient line
        cfg = self.state.setdefault("settings", {})
        self.sound = cfg.get("sound", True)
        if cfg.get("theme") in THEMES:
            set_theme(cfg["theme"])
        self.session = self.make_session() if TTY else None
        self.last_sql = None
        self.last_case = None
        self.fast = not TTY
        self.did = None
        self.tut_skipped = False
        self.from_file = False
        self.train = None        # index into DRILLS while in the Training Room
        self.train_wrong = 0
        self.state.setdefault("drills", [])
        self.migrate()
        t = self.state.get("tutorial")
        fresh = not self.state["cases"] and not self.state["log"]
        self.tut = t if isinstance(t, int) else (0 if fresh and t != "done" else None)
        while self.tut is not None and self.tut in self.off_steps:
            self.tut += 1
        if self.tut is not None and (not fresh or not 0 <= self.tut < len(TUTORIAL)):
            self.tut = None
            self.state["tutorial"] = "done"

    def migrate(self):
        """Progress used to be stored by position; lessons now carry stable ids."""
        import lessons as course
        legacy = getattr(course, "LEGACY", {})
        ids = set(ALL_IDS)
        moved = [legacy.get(x, x) for x in self.state.get("drills", [])]
        self.state["drills"] = [x for i, x in enumerate(moved) if x in ids and x not in moved[:i]]
        self.state["bonus_xp"] = len(self.state["drills"]) * play.DRILL_XP
        # what you carry follows from the lessons you finished, so a sync can never lose an item
        items = self.state.setdefault("items", [])
        for li, lesson in enumerate(LESSONS):
            item = lesson.get("quest", {}).get("item")
            if not lesson["drills"] or not all(self.drill_done(li, k) for k in range(len(lesson["drills"]))):
                continue
            if item and item not in items:
                items.append(item)
            stars = self.state.setdefault("stars", {})
            if self.lesson_key(li) not in stars:
                slips = self.state.get("slips", {}).get(self.lesson_key(li), 0)
                stars[self.lesson_key(li)] = 3 if slips == 0 else 2 if slips <= 3 else 1
        if DRILLS and self.n_done() >= len(DRILLS) and "Basement Graduate" not in self.state.setdefault("badges", []):
            self.state["badges"].append("Basement Graduate")
        # drills done before the game kept dates: stamped today. Those from a lesson with slips come
        # back in a week, the rest once in 35 days, so an old file never wakes up to a full board.
        memory, day = self.mem(), play.today().isoformat()
        for li, di in DRILLS:
            did = self.drill_id(li, di)
            if did in self.state["drills"] and not isinstance(memory.get(did), dict):
                shaky = self.state.get("slips", {}).get(self.lesson_key(li), 0) > 0
                memory[did] = {"last": day, "step": 2 if shaky else play.CLEAN_STEP, "slips": 0}

    # ---------- input ----------

    def make_session(self):
        """Line editing with history (arrow keys) and TAB completion. Plain input() if unavailable."""
        try:
            from prompt_toolkit import PromptSession
            from prompt_toolkit.completion import Completer, Completion
            from prompt_toolkit.history import FileHistory

            cols = [r[0] for r in self.con.execute(
                "select distinct column_name from information_schema.columns order by 1").fetchall()]
            tables = [r[0] for r in self.con.execute("show tables").fetchall()]
            keywords = ("SELECT FROM WHERE GROUP BY ORDER HAVING LIMIT DISTINCT COUNT SUM AVG MIN MAX ROUND "
                        "JOIN LEFT ON AND OR NOT IN IS NULL LIKE ILIKE BETWEEN AS DESC ASC CASE WHEN THEN ELSE END "
                        "COALESCE CAST SUBSTR WITH OVER PARTITION UNION ALL EXISTS INTEGER DATE").split()
            game = self

            class Words(Completer):
                def get_completions(self, document, complete_event):
                    before = document.text_before_cursor
                    word = re.search(r"[\w.]*$", before).group(0).split(".")[-1]
                    if not word:
                        return
                    pool = tables + cols + keywords
                    if not before.strip().count(" "):
                        pool = sorted(k.upper() for k in game.commands) + ["QUIT", "UP"] + pool
                    seen = set()
                    for c in pool:
                        if c.lower().startswith(word.lower()) and c.lower() not in seen:
                            seen.add(c.lower())
                            yield Completion(c, start_position=-len(word))

            return PromptSession(history=FileHistory(str(play.saves.history_path())), completer=Words(),
                                 complete_while_typing=False, enable_history_search=True)
        except Exception:
            return None

    def ask(self, text):
        if self.session is not None:
            try:
                from prompt_toolkit.formatted_text import ANSI
                return self.session.prompt(ANSI(text))
            except (EOFError, KeyboardInterrupt):
                raise
            except Exception:
                self.session = None
        return input(text)

    def beep(self, tune):
        if not self.sound or not TTY:
            return

        def go():
            try:
                import winsound
                for freq, ms in TUNES[tune]:
                    winsound.Beep(freq, ms)
            except ImportError:  # not Windows: the terminal bell is all there is
                if tune in ("wrong", "promote", "badge", "lock"):
                    sys.stdout.write("\a")
                    sys.stdout.flush()
            except Exception:
                pass

        threading.Thread(target=go, daemon=True).start()

    def pick(self, name, default):
        """A random line from the world file, or the default."""
        lines = getattr(world, name, None) if world else None
        return random.choice(lines) if lines else default

    def place(self):
        if not world:
            return {}
        return world.PLACES.get("basement" if self.train is not None else min(self.lvl, 4), {})

    # ---------- output ----------

    def say(self, text="", colour=None, delay=0.012):
        colour = colour or G
        for line in text.split("\n"):
            sys.stdout.write(colour + line + X + "\n")
            sys.stdout.flush()
            if not self.fast:
                time.sleep(delay)

    def wrap(self, text, colour=None, indent=" ", hang=0):
        for para in text.split("\n"):
            self.say(textwrap.fill(para, WIDTH - 2, initial_indent=indent, subsequent_indent=indent + " " * hang) if para.strip() else "", colour)

    def code(self, text, lead="     ", colour=None, delay=0.012):
        """A line of SQL, folded at a space if it is wider than the screen."""
        for i, part in enumerate(textwrap.wrap(text, WIDTH - len(lead) - 4, break_long_words=False) or [""]):
            self.say((lead if i == 0 else " " * len(lead) + "    ") + part, colour, delay)

    def rule(self, colour=None):
        colour = colour or D
        self.say("─" * WIDTH, colour, 0)

    def pause(self):
        if TTY:
            try:
                input(D + " [press ENTER]" + X)
            except EOFError:
                pass

    # ---------- where we are ----------

    @property
    def lvl(self):
        return play.level(self.state, self.cases)

    @property
    def case(self):
        c = self.cases.get(self.chosen)
        if c and not play.done(self.state, c["id"]) and c["level"] <= self.lvl and not c.get("withheld"):
            return c
        self.chosen = None
        return play.open_case(self.state, self.cases)

    @staticmethod
    def stamp():
        try:
            return play.saves.state_path().stat().st_mtime_ns
        except OSError:
            return None

    def refresh(self):
        """Pick up progress written by another window or by play.py."""
        if self.stamp() != self.seen:
            self.state = play.load_state()
            self.state.setdefault("drills", [])
            self.state.setdefault("settings", {})
            self.migrate()
            self.seen = self.stamp()

    def prompt(self):
        if self.tut is not None:
            return f"{D}[ORIENTATION · step {self.tut + 1} of {len(TUTORIAL)}]{X}\n{B}> {X}"
        if self.quiz:
            return f"{D}[STAR'S QUIZ · question {self.quiz['i'] + 1} of {len(self.quiz['q'])} · A, B or C]{X}\n{B}> {X}"
        if self.puzzle:
            return f"{D}[PUZZLE · numbers in order · HINT · PUZZLE deals another]{X}\n{B}> {X}"
        if self.train is not None:
            li, di = DRILLS[self.train]
            return f"{D}[BASEMENT · lesson {li + 1} of {len(LESSONS)} · drill {di + 1} of {len(LESSONS[li]['drills'])}]{X}\n{B}> {X}"
        c = self.case
        where = FLOORS[min(self.lvl, 4)][0]
        tag = f"case {c['id']}" if c else "no case"
        return f"{D}[{where} · {tag}]{X}\n{B}> {X}"

    def boot(self):
        if TTY:
            os.system("cls" if os.name == "nt" else "clear")
        for line, d in [
            ("CASEBOOK BIOS v1.986  (C) Registry Systems", 0.25),
            ("640K base memory ... OK", 0.2),
            (f"Mounting drive C:\\CASEBOOK.DB ... {self.count_rows():,} records", 0.3),
            (f"Loading {NAME} ...", 0.4),
        ]:
            self.say(" " + line, D, 0)
            if not self.fast:
                time.sleep(d)
        self.beep("boot")
        self.say(title_art(shutil.get_terminal_size((100, 40)).columns, (
            ("A  T E X T  A D V E N T U R E  I N  S Q L", A),
            (f"invented records · {len(self.cases)} cases · {len(DRILLS)} training drills", D))), B, 0.03)
        self.wrap(STANDING + "\n", D)
        if not self.state["log"] and not self.state["cases"] and self.state.get("tutorial") is None:
            self.wrap(
                "It is your first morning. They have given you a badge, a "
                "desk in the Registry on the ground floor, and a terminal wired to "
                "every filing cabinet in the building. The house puts money into ventures, some of them "
                "bakeries. People will send you questions. "
                "The cabinets hold the answers, though never quite where you expect.\n\n"
                "The lift only stops at floors your badge allows. Solve what lands on "
                "your desk, and the badge improves.\n"
            )
        elif self.tut is not None:
            self.say(" Orientation resumes where you left it.\n", A)
        else:
            self.wrap(self.pick("MORNING", "The strip lights flicker on."), D)
            self.say(f" Welcome back, {play.RANKS[min(self.lvl, 5)]}." + (" Type CASE to pick up where you left off." if self.case else "") + "\n", A)
            self.say(f" Training Room: {self.n_done()} of {len(DRILLS)} drills done.\n", D)
        self.cmd_status()
        self.records_notice()
        if self.tut is not None:
            return self.tut_show()
        if not self.state["log"]:
            self.say(" Type HELP for what you can do. Type CASE to read your request.\n", A)
        self.shift_card()
        self.warmup_offer(" " + self.pick("WARMUP_OFFER", "The Chalk Keeper has left {n} on the board downstairs.")
                          + " YES takes {them} now, NO leaves {them}.")

    def count_rows(self):
        tables = [t for (t,) in self.con.execute("show tables").fetchall()]
        return sum(self.con.execute(f"select count(*) from {t}").fetchall()[0][0] for t in tables)

    # ---------- tutorial ----------

    def step(self):
        """The current orientation step, with today's figures filled in."""
        if ("step", self.tut) not in self.views:
            self.views["step", self.tut] = drift.resolve(self.con, TUTORIAL[self.tut])[0]
        return self.views["step", self.tut]

    def records_notice(self):
        """One line, when the records on this machine do not support everything the game was written on."""
        folders = sum(1 for c in self.cases.values() if play.away(self.state, c))
        drills = len(ALL_IDS) - len(DRILLS)
        if folders or drills:
            what = " and ".join(x for x in (count(folders, "folder") if folders else "", count(drills, "drill") if drills else "") if x)
            self.wrap(f"A note from Records: {what} {'is' if folders + drills == 1 else 'are'} away for re-filing. The records "
                      "that arrived on this machine no longer support them. Nothing waits on them.\n", D)

    def tut_show(self):
        step = self.step()
        self.tut_misses = 0
        self.say()
        self.say(f" ORIENTATION · {step['act']} · {self.tut + 1} of {len(TUTORIAL)}"
                 + ("    (SKIP passes a step, SKIP ALL ends orientation)" if self.tut == 0 else ""), D)
        self.wrap(step["say"])
        if step.get("meet"):
            self.star_meet()
        kind = step["kind"]
        if "card" in step:
            self.say()
            for line in step["card"].split("\n"):
                self.code(line, "     ", B)
        if kind == "fix":
            self.say()
            self.code(step["broken"], "     ", R)
            self.show(step["broken"], remember=False)
            self.wrap(step["after"])
        if kind == "choice":
            self.say()
            self.wrap("► " + step["ask"], A)
            self.say()
            for letter, option in zip("ABC", step["options"]):
                self.say(f"     {letter})  {option}", G)
            self.say("\n Type A, B or C.\n", D)
        elif kind == "ask":
            self.say()
            self.wrap("► " + step["ask"] + ".", A)
            self.say()
        else:
            self.say()
            self.wrap("► " + step["do"] + ".", A)
            self.say()

    def tut_miss(self, text=None):
        step = self.step()
        self.tut_misses = getattr(self, "tut_misses", 0) + 1
        if text:
            self.wrap(text, A)
        if step.get("nudge") and (self.tut_misses >= 2 or not text):
            self.wrap("\"" + step["nudge"] + "\"", A)
        if self.tut_misses >= 3:
            self.say(" (SKIP passes this step.)", D)
        self.say()

    def tut_ok(self, extra=None):
        self.say(" \"" + random.choice(["Good.", "Good. Next.", "Quite so.", "There. Painless.", "Yes. Moving on."]) + "\"", G)
        if extra:
            self.wrap("\"" + extra + "\"", G)
        self.tut_next()

    def tut_answer(self, line):
        """Typed text on an ask or choice step. True if it was taken as an answer."""
        step = self.step()
        text = line.strip().rstrip(";.").strip("'\" ").lower()
        if step["kind"] == "choice":
            letter = {"1": "a", "2": "b", "3": "c"}.get(text.strip("()"), text.strip("()"))
            if letter not in ("a", "b", "c"):
                return False
            if "abc".index(letter) != step["answer"]:
                self.beep("wrong")
                self.tut_miss("\"Not that one. " + step["why_not"].get(letter.upper(), "") + "\"")
                return True
            self.beep("drill")
            self.tut_ok(step["why"])
            return True
        if step["kind"] == "ask":
            right = False
            wants = list(step.get("answers", []))
            if step.get("answer_sql"):          # read off today's records, never from a figure in this file
                try:
                    for (v,) in self.con.execute(step["answer_sql"]).fetchall():
                        v = norm(v)
                        wants += [v] if isinstance(v, float) else [str(v).lower(), str(v).lower().replace("_", " "), str(v).lower().replace("_", "")]
                except duckdb.Error:
                    pass
            for want in wants:
                if isinstance(want, (int, float)):
                    number = re.search(r"-?\d[\d,]*(?:\.\d+)?", text)
                    right = right or (number is not None and abs(float(number.group(0).replace(",", "")) - want) < 0.01)
                else:
                    right = right or text == want
            if not right:
                self.beep("wrong")
                self.tut_miss("\"Not quite. Look again; the answer is on the screen.\"" if self.tut_misses == 0 else None)
                return True
            self.beep("drill")
            self.tut_ok(step.get("ok"))
            return True
        return False

    def tut_next(self):
        self.tut += 1
        while self.tut in self.off_steps:       # a step today's records cannot carry is passed over, at no cost
            self.tut += 1
        self.last_sql = None
        if self.tut >= len(TUTORIAL):
            return self.tut_finish(completed=not self.tut_skipped)
        self.state["tutorial"] = self.tut
        play.save(self.state, self.cases)
        self.tut_show()

    def tut_finish(self, completed):
        self.tut = None
        self.last_sql = self.last_case = None
        self.state["tutorial"] = "done"
        if completed:
            self.say(TUTORIAL_END, G)
            if "Orientation Day" not in self.state["badges"]:
                self.state["badges"].append("Orientation Day")
                self.say("   ★ BADGE: ORIENTATION DAY ★", A, 0.1)
                self.say("     You found the cabinets, the semicolon, and the tube.\n", A)
        else:
            self.say("\n The Registrar shrugs. \"Your funeral.\" TUTORIAL brings me back.\n", D)
        self.shift()                 # today's card is drawn quietly, so the first day counts
        play.save(self.state, self.cases)
        self.say(" Type TRAIN for the Training Room, or CASE for your first real request.", A)
        self.say(" (SHIFT suggests a quarter of an hour's work, if you would rather be told.)\n", D)

    @staticmethod
    def alias_slip(sql):
        """SELECT a b FROM: the missing comma that turns b into a new name for a."""
        m = re.search(r"\bselect\s+(?!distinct\b|all\b)(\w+)\s+(?!from\b|as\b)(\w+)\s*(,|\bfrom\b)", sql or "", re.I)
        if m:
            return (f"There is no comma between {m.group(1)} and {m.group(2)}, so the terminal read {m.group(2)} as a new "
                    f"name for {m.group(1)}: one column, wearing the other one's heading. Put the comma in.")
        return None

    def tut_why(self, step):
        """Something specific to say about a query that missed, if there is anything."""
        slip = self.alias_slip(self.last_sql)
        if slip:
            return "\"" + slip + "\""
        if step.get("zero"):
            try:
                rows = self.con.execute(self.last_sql).fetchall()
            except duckdb.Error:
                return None
            if not rows or (len(rows) == 1 and len(rows[0]) == 1 and rows[0][0] == 0):
                return "\"" + step["zero"] + "\""
        return None

    def tut_check(self, step):
        """Does the last query do what this step asked?"""
        if not self.last_sql:
            return False
        try:
            if step.get("needs") and not all(n in self.last_sql.lower() for n in step["needs"]):
                return False
            return self.compare(step.get("match"), shape=step.get("shape")) == "CORRECT"
        except duckdb.Error:
            return False

    def tut_advance(self):
        step = self.step()
        kind = step["kind"]
        if kind == "cmd":
            if step["want"] == self.did:
                if step.get("line") and not re.search(step["line"], getattr(self, "typed", ""), re.I):
                    return self.wrap("\"Nearly. " + step["do"] + ", exactly as written.\"\n", A)
                self.tut_ok()
            return
        if kind in ("ask", "choice"):
            if self.did == "sql" or (self.did or "").startswith("cmd_"):
                self.say(" (The Registrar is still waiting for an answer: " + ("A, B or C" if kind == "choice" else "type it by itself") + ".)\n", D)
            return
        if self.did != "sql":
            return
        if kind == "slip":
            why = None if self.tut_check(step) else self.tut_why(step)
            if why:
                return self.wrap(why + "\n", A)
            return self.say(" \"If that is the answer to the slip, type SUBMIT.\"\n", A)
        if self.tut_check(step):
            return self.tut_ok()
        self.tut_miss(self.tut_why(step) or "\"It runs, which is something, but it is not what was asked.\"")

    def tut_submit(self):
        step = self.step()
        if step["kind"] != "slip" or not self.last_sql:
            return self.say(" \"Nothing to hand in yet. " + step.get("do", step.get("ask", "")) + ".\"\n", A)
        self.say("\n You roll the printout into the tube. FWOOMP.", G)
        if TTY:
            time.sleep(0.8)
        if not self.tut_check(step):
            self.beep("wrong")
            self.say(" THUNK. It comes back with a red practice stamp: NOT WHAT WAS ASKED.", R)
            return self.tut_miss(self.tut_why(step) or "\"No harm done; it is a practice slip. Look at what it asks for, run another query, SUBMIT again.\"")
        self.beep("right")
        self.say(" DING. A green practice slip comes back: CORRECT.", B)
        self.tut_ok("That is the whole job. The real ones are longer and nobody hands you the query." if "card" in step
                    else "And nobody handed you that one. Remember how it felt; it is the job.")

    def compare(self, want_sql, ordered=False, shape=None):
        """Verdict for the last query run against a reference query."""
        got = [tuple(norm(v) for v in r) for r in self.con.execute(self.last_sql).fetchall()]
        want = [tuple(norm(v) for v in r) for r in self.con.execute(want_sql).fetchall()] if want_sql else []
        if shape:
            if want:                             # the shape of the reference today, not of the day it was written
                shape = (len(want), len(want[0]))
            if len(got) != shape[0]:
                return f"WRONG: {len(got)} rows, expected {shape[0]}"
            if got and len(got[0]) != shape[1]:
                return f"WRONG: {len(got[0])} columns, expected {shape[1]}"
            return "CORRECT"
        if not want:
            return "CORRECT" if not got else f"WRONG: {len(got)} rows, expected 0"
        if got and len(got[0]) != len(want[0]):
            return f"WRONG: {len(got[0])} columns, expected {len(want[0])}"
        if len(got) != len(want):
            return f"WRONG: {len(got)} rows, expected {len(want)}"
        if all(rows_equal(a, b) for a, b in zip(got, want)):
            return "CORRECT"
        if all(rows_equal(a, b) for a, b in zip(sorted(got, key=key), sorted(want, key=key))):
            return "WRONG: the right rows, in the wrong order" if ordered else "CORRECT"
        if len(want[0]) > 1:
            def shuffled(rows):   # each row's values in a fixed order, so column order stops mattering
                return sorted((tuple(sorted(r, key=lambda v: (type(v).__name__, str(v)))) for r in rows), key=key)
            if all(rows_equal(x, y) for x, y in zip(shuffled(got), shuffled(want))):
                return "WRONG: the right columns, in the wrong order"
            off = [j + 1 for j in range(len(want[0]))
                   if not all(rows_equal((x,), (y,)) for x, y in zip(sorted(((r[j],) for r in got), key=key), sorted(((r[j],) for r in want), key=key)))]
            if 0 < len(off) < len(want[0]):
                return f"WRONG: the right shape, but column{'s' if len(off) > 1 else ''} {' and '.join(map(str, off))} {'hold' if len(off) > 1 else 'holds'} different values"
        return "WRONG: the right shape, but some values differ"

    # ---------- training room ----------

    @staticmethod
    def drill_id(li, di):
        return LESSONS[li]["drills"][di].get("id") or f"{li + 1}.{di + 1}"

    def drill_done(self, li, di):
        return self.drill_id(li, di) in self.state["drills"]

    def n_done(self):
        """Drills done among those in use today."""
        return sum(1 for li, di in DRILLS if self.drill_id(li, di) in self.state["drills"])

    def lesson(self, li):
        """Lesson li as shown today: quest figures filled in, worked examples that no longer hold left out."""
        if ("lesson", li) not in self.views:
            self.views["lesson", li] = drift.lesson_view(self.con, LESSONS[li], LOCKS[li])
        return self.views["lesson", li]

    def drill(self):
        li, di = DRILLS[self.train]
        did = self.drill_id(li, di)
        if did not in self.views:
            self.views[did] = drift.resolve(self.con, LESSONS[li]["drills"][di])[0]
        return self.lesson(li), self.views[did], did

    def kind(self):
        return self.drill()[1].get("kind", "query") if self.train is not None else None

    def train_first_open(self, start=0):
        for i in list(range(start, len(DRILLS))) + list(range(start)):
            if not self.drill_done(*DRILLS[i]):
                return i
        return None

    def cmd_train(self, _=None):
        if self.tut is not None:
            return self.say(" \"Orientation first. It is short.\" (SKIP ALL if you insist.)\n", A)
        if not DRILLS:
            return self.wrap("The basement door is locked, and a card is pinned to it: \"Training Room closed for re-filing. "
                             "The records that arrived on this machine do not support the lessons.\"\n", A)
        nxt = self.train_first_open()
        self.review = None
        self.train = nxt if nxt is not None else 0
        self.train_wrong, self.last_sql, self.last_case = 0, None, None
        self.say("\n You take the BASEMENT key and go down the stairs.", G)
        self.art()
        self.say(f"\n {BASEMENT[0]}: {BASEMENT[1]}", B)
        self.wrap(BASEMENT[2])
        if nxt is None:
            self.say("\n You have done every drill. They are all still here to repeat. LESSONS lists them.", A)
        if not self.state["drills"]:
            self.say(TRAIN_HELP, D, 0.004)
            self.star_meet()
        else:
            self.say(" HELP lists what you can do down here.\n", D)
        self.train_show()
        self.warmup_offer(" (On a corner of the board the Chalk Keeper has also left {n}. YES takes {them} first; "
                          "anything else carries on here.)")

    def train_show(self, brief=False):
        lesson, d, _ = self.drill()
        li, di = DRILLS[self.train]
        quest = lesson.get("quest", {})
        if not brief:
            self.rule()
            self.say(f" LESSON {li + 1}: {lesson['title'].upper()}", B)
            if quest.get("hook") and not any(self.drill_done(li, k) for k in range(len(lesson["drills"]))):
                self.wrap(quest["hook"], A)
                self.say()
            self.wrap(lesson["say"])
            self.say()
            for line in lesson["pattern"].split("\n"):
                self.code(line, "     ", B)
            for demo in lesson.get("demo", []):
                self.say("\n The Chalk Keeper types one, so you can see it work:", D)
                for line in demo["sql"].strip().rstrip(";").split("\n"):
                    self.code(line, "   > ", B, 0.05)
                self.show(demo["sql"], remember=False)
                self.wrap("↑ " + demo["note"], A)
            if lesson.get("no_demo"):
                self.say()
                self.wrap("The Chalk Keeper usually types one here, so you can see it work. Today's records hold nothing "
                          "the example could stand on, so the keyboard stays untouched. The pattern above is the "
                          "whole demonstration; the drills still hold.", D)
            self.rule()
        label = (f"WARM-UP {self.review_total - len(self.review) + 1} of {self.review_total} · from lesson {li + 1}" if self.review
                 else f"{self.meter(li, di)}  {di + 1} of {len(lesson['drills'])}")
        kind = d.get("kind", "query")
        if kind == "choice":
            self.wrap(f"► {label} · WHAT DO YOU THINK? {d['ask']}", A)
            if d.get("show"):
                self.say()
                for line in d["show"].strip().split("\n"):
                    self.code(line, "     ", B)
            self.say()
            for letter, option in zip("ABC", d["options"]):
                self.wrap(f"{letter})  {option}", G, "     ")
            self.say("\n Type A, B or C.\n", D)
        elif kind == "blank":
            self.wrap(f"► {label} · FILL THE GAP: {d['do']}", A)
            self.say()
            for line in d["template"].strip().split("\n"):
                self.code(line, "     ", B)
            self.say("\n Type only what belongs in the ____ .   HINT · ANSWER · NEXT\n", D)
        elif kind == "value":
            self.wrap(f"► {label} · THE LOCK: {d['do']}", A)
            if quest.get("lock"):
                self.wrap(quest["lock"], D)
            self.say(" Query however you like. When you know, type the answer by itself.   HINT · ANSWER · NEXT\n", D)
        else:
            broken = d.get("broken")
            if broken:
                self.wrap(f"► {label} · FIX IT: {broken.get('note', 'Someone left this on the blackboard.')}", A)
                self.say()
                for line in broken["sql"].strip().split("\n"):
                    self.code(line, "     ", R)
                self.show(broken["sql"], remember=False)
                self.wrap(f"It should give: {d['do']}", A)
                self.say(" Type a version that works, then SUBMIT.   HINT · ANSWER · NEXT\n", D)
            else:
                self.wrap(f"► {label} · YOUR TURN: {d['do']}", A)
                self.say(" Run a query, then SUBMIT.   HINT · ANSWER · NEXT · UP\n", D)

    def lesson_key(self, li):
        return LOCKS[li].get("id") or f"{li + 1}.{len(EVERY[li])}"

    def slip(self):
        """A miss on a drill not yet done counts against the lesson's stars."""
        li, di = DRILLS[self.train]
        self.combo = 0
        self.shaky()
        if not self.drill_done(li, di):
            slips = self.state.setdefault("slips", {})
            slips[self.lesson_key(li)] = slips.get(self.lesson_key(li), 0) + 1
        play.save(self.state, self.cases)

    # ---------- what the game remembers: old drills come back when they are due ----------

    def mem(self):
        """Per drill id: {"last": day it was last answered or slipped on, "step": place on the ladder
        of play.INTERVALS, "slips": how often it went wrong}. Past the last step a drill is retired."""
        if not isinstance(self.state.get("memory"), dict):
            self.state["memory"] = {}
        return self.state["memory"]

    @staticmethod
    def due_in(m):
        """Days until this drill is due back (zero or less: due). None if it is retired or unreadable."""
        try:
            step, last = int(m.get("step", 0)), datetime.date.fromisoformat(m["last"])
        except (KeyError, TypeError, ValueError, AttributeError):
            return None
        if step >= len(play.INTERVALS):
            return None
        return (last - play.today()).days + play.INTERVALS[max(step, 0)]

    def due(self):
        """Indexes into DRILLS of finished drills that are due back: the shakiest and most overdue first."""
        memory, done, out = self.mem(), set(self.state["drills"]), []
        for i, (li, di) in enumerate(DRILLS):
            did = self.drill_id(li, di)
            left = self.due_in(memory.get(did)) if did in done else None
            if left is not None and left <= 0:
                out.append((int(memory[did].get("step", 0)), left, i))
        return [i for _, _, i in sorted(out)]

    def shaky(self):
        """A wrong attempt, HINT, ANSWER or Star past her first step: back to the start of the ladder."""
        if self.train is None:
            return
        did, memory = self.drill()[2], self.mem()
        old = memory.get(did) if isinstance(memory.get(did), dict) else {}
        try:
            slips = int(old.get("slips", 0)) + 1
        except (TypeError, ValueError):
            slips = 1
        memory[did] = {"last": play.today().isoformat(), "step": 0, "slips": slips}
        self.shaky_now.add(did)

    def recall(self, did, first):
        """A right answer: move the drill on the ladder. Returns a line to print, or None."""
        memory, day = self.mem(), play.today()
        m = memory.get(did) if isinstance(memory.get(did), dict) else None
        slipped = did in self.shaky_now or bool(first and m and m.get("slips"))
        self.shaky_now.discard(did)
        if slipped:
            memory[did] = {"last": day.isoformat(), "step": 0, "slips": max(1, m.get("slips", 1) if m else 1)}
            if not first:
                return "It slipped, so it goes back to the start: on the board again tomorrow."
            if self.told_kept:
                return "(Kept for tomorrow.)"
            self.told_kept = True
            return ("The Chalk Keeper copies that one into a corner of the board. What slips comes back: "
                    "tomorrow first, then at longer and longer intervals.")
        if first or m is None:
            memory[did] = {"last": day.isoformat(), "step": play.CLEAN_STEP, "slips": 0}
            return None
        left = self.due_in(m)
        if left is None or left > 0:
            return None                      # not due: practice, but no proof of anything
        try:
            days = (day - datetime.date.fromisoformat(m["last"])).days
        except (KeyError, TypeError, ValueError):
            days = 0
        m["step"], m["last"] = int(m.get("step", 0)) + 1, day.isoformat()
        self.state["recalls"] = self.state.get("recalls", 0) + 1
        self.review_held += 1
        after = f"after {count(days, 'day')}"
        if m["step"] >= len(play.INTERVALS):
            return f"Still yours {after}. The Chalk Keeper rubs it off the board for good.  Recalled: {self.state['recalls']}"
        return f"It held {after}. Next look in {count(play.INTERVALS[m['step']], 'day')}.  Recalled: {self.state['recalls']}"

    def warmup_offer(self, text):
        """Say that old drills are due, once. YES or NO on the next line answers; anything else lets it lapse."""
        n = min(5, len(self.due()))
        if not n or self.offer_off or self.tut is not None or self.review or self.state.get("warmed") == play.today().isoformat():
            return
        self.offer = True
        self.wrap(text.strip().format(n=count(n, "old one"), them="them" if n > 1 else "it") + "\n", A)

    # ---------- today's shift: a suggested quarter of an hour ----------

    def lesson_have(self, li):
        return sum(self.drill_done(li, k) for k in range(len(LESSONS[li]["drills"])))

    def case_blockers(self, c):
        """Lessons (1-based) the case needs that are not finished yet."""
        return [n for n in CASE_LESSONS.get(c["id"], [])
                if 1 <= n <= len(LESSONS) and self.lesson_have(n - 1) < len(LESSONS[n - 1]["drills"])]

    def shift(self, create=True):
        """Today's card. Drawn once a day from where the player stands, then kept in the progress file."""
        sh, day = self.state.get("shift"), play.today().isoformat()
        if isinstance(sh, dict) and sh.get("date") == day and isinstance(sh.get("items"), list) and isinstance(sh.get("done"), list):
            return sh
        if not create or self.tut is not None:
            return None
        items = []
        due = self.due()
        if due and self.state.get("warmed") != day:
            items.append({"kind": "warmup", "n": min(5, len(due))})
        nxt = self.train_first_open()
        if nxt is not None:
            li = DRILLS[nxt][0]
            have, total = self.lesson_have(li), len(LESSONS[li]["drills"])
            items.append({"kind": "lesson", "lesson": li, "goal": total if total - have <= 7 else have + 5})
        c = play.open_case(self.state, self.cases)
        if c and not self.case_blockers(c):
            items.append({"kind": "case", "id": c["id"], "base": self.state["cases"].get(c["id"], {}).get("attempts", 0)})
        if not items:
            items.append({"kind": "puzzle", "goal": self.state.get("puzzles", 0) + 1})
        sh = self.state["shift"] = {"date": day, "items": items, "done": [], "over": False}
        return sh

    def item_done(self, it):
        try:
            kind = it["kind"]
            if kind == "warmup":
                return self.state.get("warmed") == play.today().isoformat()
            if kind == "lesson":
                return self.lesson_have(it["lesson"]) >= min(it["goal"], len(LESSONS[it["lesson"]]["drills"]))
            if kind == "case":
                return play.done(self.state, it["id"]) or self.state["cases"].get(it["id"], {}).get("attempts", 0) > it["base"]
            if kind == "puzzle":
                return self.state.get("puzzles", 0) >= it["goal"]
        except (KeyError, IndexError, TypeError):
            pass
        return True                          # a line this build cannot read must not hold the shift open

    def shift_line(self, it, done):
        """(command, sentence, short name) for one line of the card."""
        kind = it.get("kind")
        try:
            if kind == "warmup":
                return "WARMUP", f"{count(it.get('n', 5), 'old drill').capitalize()}, back on the board downstairs.", "the warm-up"
            if kind == "lesson":
                li = it["lesson"]
                left = min(it["goal"], len(LESSONS[li]["drills"])) - self.lesson_have(li)
                whole = it["goal"] >= len(LESSONS[li]["drills"])
                what = ("" if whole else ": today's drills") if done else (
                    f": {count(left, 'drill')} to finish it" if whole else f": {count(left, 'more drill')}")
                return "TRAIN", f"Lesson {li + 1}{what}. ({LESSONS[li]['title']})", f"lesson {li + 1}" if whole else f"today's drills in lesson {li + 1}"
            if kind == "case":
                c = self.cases[it["id"]]
                closed = play.done(self.state, c["id"])
                return ("CASE", f"Case {c['id']}, \"{c['title']}\": " + (("closed." if closed else "one attempt handed in.") if done else "hand in one attempt."),
                        f"case {c['id']} closed" if closed else f"an attempt at case {c['id']}")
            if kind == "puzzle":
                return "PUZZLE", "A query in pieces, to put back in order.", "the puzzle"
        except (KeyError, IndexError, TypeError):
            pass
        return "", "Something the card no longer remembers.", "one item"

    def shift_card(self):
        sh = self.shift()
        if sh is None:
            return
        self.say(" TODAY'S SHIFT · about a quarter of an hour", B)
        for it in sh["items"]:
            ticked = it.get("kind") in sh["done"]
            cmd, text, _ = self.shift_line(it, ticked)
            lead = f"   [{'✔' if ticked else ' '}] {cmd:<7} "
            for i, part in enumerate(textwrap.wrap(text, WIDTH - len(lead) - 2) or [""]):
                self.say((lead if i == 0 else " " * len(lead)) + part, D if ticked else G)
        c = play.open_case(self.state, self.cases)
        blockers = self.case_blockers(c) if c and not any(it.get("kind") == "case" for it in sh["items"]) else []
        if blockers:
            rest = (", then " + " and ".join(filter(None, [", ".join(map(str, blockers[1:-1])), str(blockers[-1])]))) if len(blockers) > 1 else ""
            self.wrap(f"Case {c['id']} can wait in the tray: lesson {blockers[0]} stands in the way{rest}. (CASE opens it anyway.)", D, "       ")
        if sh.get("over"):
            self.say(f" Shift over for today. Anything further is overtime. {self.shift_tally()}\n", A)
        else:
            self.say(" A suggestion, never an order. SHIFT shows this card again.\n", D)

    def shift_tally(self):
        n, run = len(play.shift_days(self.state)), play.shift_streak(self.state)
        return f"Shifts worked: {n}" + (f" · {count(run, 'day')} running." if run > 1 else ".")

    def shift_tick(self):
        """Tick what has just been done. When the last item goes, the shift is over, and says so once."""
        if self.tut is not None:
            return
        sh = self.shift()
        if sh is None or sh.get("over"):
            return
        new = [it for it in sh["items"] if it.get("kind") not in sh["done"] and self.item_done(it)]
        sh["done"] += [it.get("kind") for it in new]
        left = sum(it.get("kind") not in sh["done"] for it in sh["items"])
        if not new and left:                 # nothing new; but a sync can bring in the last tick, and that closes it
            return
        if left:
            names = " and ".join(self.shift_line(it, True)[2] for it in new)
            self.say(f" ✔ Shift card: {names}. {count(left, 'item').capitalize()} to go. (SHIFT shows it.)", A)
        else:
            sh["over"] = True
            day = play.today().isoformat()
            self.state["shift_days"] = sorted(set(play.shift_days(self.state)) | {day})
            self.beep("badge")
            self.say("\n ═══ SHIFT OVER ═══", A, 0.1)
            self.wrap(self.pick("SHIFT_OVER", "Everything on today's card has a tick against it. You could go home. Nobody would check."), G)
            self.say(f" {self.shift_tally()} Everything still works; it is merely overtime now.", D)
        play.save(self.state, self.cases)

    def cmd_shift(self, _=None):
        if self.tut is not None:
            self.say(" \"Orientation first. Shifts are for people who have been inducted.\"\n", A)
            return False
        self.say()
        self.shift_tick()
        self.shift_card()

    def stars(self, li):
        n = self.state.get("stars", {}).get(self.lesson_key(li))
        return "★" * n + "☆" * (3 - n) if n else "   "

    def meter(self, li, di):
        cells = ["■" if self.drill_done(li, k) else "□" for k in range(len(LESSONS[li]["drills"]))]
        cells[di] = "◆"
        return "".join(cells[:-1]) + "╡" + cells[-1]

    def train_miss(self, d, detail=None, diagnose=False, why=None):
        self.slip()
        self.train_wrong += 1
        self.beep("wrong")
        said = why or (self.diagnose(d) if diagnose else None)
        lines = getattr(world, "DRILL_WRONG", None) if world else None
        opener = random.choice(lines) if lines and said else "Not yet."
        self.say(" " + (opener if said else opener.rstrip(":") ), R)
        if detail and not (said and "wrong order" in detail):
            self.say(f" {detail}", R)
        if said:
            self.wrap(said, A)
        elif (self.train_wrong >= 2 or d.get("kind") == "blank") and d.get("tip"):
            self.wrap("Hint: " + d["tip"], A)
        if self.train_wrong == 2 and self.star_on():
            self.star_say(star.line("nudge"))
        self.say(" Try again. Nothing is lost down here. (STAR helps in steps; HINT, ANSWER or NEXT if stuck.)\n", D)

    def train_hit(self):
        lesson, d, did = self.drill()
        li, di = DRILLS[self.train]
        first = did not in self.state["drills"]
        if first:
            self.state["drills"].append(did)
            self.state["bonus_xp"] = self.state.get("bonus_xp", 0) + play.DRILL_XP
        self.combo = self.combo + 1 if self.train_wrong == 0 else 0
        self.beep("drill")
        self.say(" ✔ " + self.pick("DRILL_RIGHT", "Correct.") + (f"  +{play.DRILL_XP} XP" if first else ""), B)
        if d.get("why"):
            self.wrap(d["why"], G)
        kept = self.recall(did, first)
        if kept:
            self.wrap(kept, A if "Recalled" in kept else D)
        if self.review is not None:
            self.review_answered += 1
        if self.train_wrong >= 2:
            self.star_remark("comeback")
        if self.combo == 5:
            self.star_remark("combo")
        if self.combo >= 3:
            self.state["best_combo"] = max(self.state.get("best_combo", 0), self.combo)
            said = {3: "Three in a row without a slip. The Chalk Keeper raises one eyebrow.",
                    5: "Five in a row. The Chalk Keeper puts the chalk down, which is high praise.",
                    8: "Eight in a row. Somewhere upstairs a filing cabinet closes itself out of respect.",
                    12: "Twelve in a row. The radiator has stopped ticking to listen.",
                    20: "Twenty in a row. The Chalk Keeper asks, carefully, whether you have done this before."}.get(self.combo)
            self.say(f" {'▰' * min(self.combo, 20)}  ROLL ×{self.combo}", A, 0.02)
            if said:
                self.beep("combo")
                self.wrap(said, A)
        if first and all(self.drill_done(li, k) for k in range(len(lesson["drills"]))):
            quest = lesson.get("quest", {})
            slips = self.state.get("slips", {}).get(self.lesson_key(li), 0)
            n = 3 if slips == 0 else 2 if slips <= 3 else 1
            self.state.setdefault("stars", {})[self.lesson_key(li)] = n
            self.say(f"\n ═══ LESSON {li + 1} COMPLETE: {lesson['title']} ═══", A, 0.1)
            self.say(f"       {'★ ' * n}{'☆ ' * (3 - n)}", A, 0.25)
            self.say("       " + ("Not one slip. The Chalk Keeper writes your initials on the board and underlines them." if n == 3
                                 else f"{slips} slip{'s' if slips != 1 else ''} on the way. Slips are how it goes in."), D)
            if LOCKS[li].get("id") in self.off:
                self.wrap("The lock itself is away with Records today. The Chalk Keeper opens it with a key and says nothing.", D)
            if quest.get("item"):
                items = self.state.setdefault("items", [])
                if quest["item"] not in items:
                    items.append(quest["item"])
                self.beep("badge")
                self.wrap(f"Inside: {quest['item']}. You take it. (INVENTORY shows what you carry.)", B)
            if quest.get("outro"):
                self.wrap(quest["outro"], G)
            self.star_remark("lesson_done")
        if self.n_done() >= len(DRILLS) and first and "Basement Graduate" not in self.state["badges"]:
            self.state["badges"].append("Basement Graduate")
            self.beep("badge")
            self.say("\n   ★ BADGE: BASEMENT GRADUATE ★", A, 0.1)
            self.say("     Every drill in the Training Room, done.", A)
        play.save(self.state, self.cases)
        if self.review is not None:
            return self.review_next()
        self.shift_tick()
        if not first and self.train + 1 < len(DRILLS) and DRILLS[self.train + 1][0] == li:
            self.train += 1          # going over a lesson again: simply the next drill
            self.train_wrong, self.last_sql = 0, None
            self.say()
            return self.train_show(brief=True)
        if not first:
            self.say(f"\n That is lesson {li + 1} again, start to finish.", A)
        self.train_move(self.train + 1)

    def train_submit(self):
        lesson, d, did = self.drill()
        kind = d.get("kind", "query")
        if kind == "choice":
            return self.say(" This one is answered with a letter: A, B or C.\n", A)
        if kind == "blank" and not self.last_sql:
            return self.say(" Type only the missing piece; the terminal does the rest.\n", A)
        if kind == "value":
            return self.say(" No printout needed for this one. Type the answer by itself: a number or a word.\n", A)
        if not self.last_sql:
            return self.say(" Run a query first. SUBMIT hands in the last result on screen.\n", A)
        try:
            verdict = self.compare(d["sql"], d.get("ordered", False), d.get("shape"))
        except duckdb.Error as e:
            return self.say(f" That one did not run. {e}\n", R)
        outer = self.last_sql
        while re.search(r"\([^()]*\)", outer):
            outer = re.sub(r"\([^()]*\)", " ", outer)
        if verdict == "CORRECT" and d.get("ordered") and not re.search(r"\border\s+by\b", outer, re.I):
            return self.train_miss(d, "The rows happen to be in the right order, but nothing in the query asks for it.",
                                   why="Without ORDER BY the cabinet promises no order at all; today's luck is not tomorrow's. Add the ORDER BY the drill asks for.")
        if verdict != "CORRECT":
            said = re.sub(r"\b1 (column|row)s\b", r"1 \1", verdict.replace("WRONG: ", ""))
            slip = self.alias_slip(self.last_sql) if "column" in said else None
            if slip:
                return self.train_miss(d, f"What came back: {said}.", why=slip)
            return self.train_miss(d, f"What came back: {said}.", diagnose=True)
        self.train_hit()

    def train_answer(self, line):
        """Input that is not a command, for the drill kinds answered by typing something short."""
        lesson, d, did = self.drill()
        kind = d.get("kind", "query")
        text = line.strip().rstrip(";").strip()
        if kind == "choice":
            letter = re.sub(r"^(option|letter|answer)\s+", "", text.strip("().:"), flags=re.I).strip("().: ").upper()
            letter = {"1": "A", "2": "B", "3": "C"}.get(letter, letter)
            for i, option in enumerate(d["options"]):
                if letter.lower() == str(option).strip().rstrip(".").lower():
                    letter = "ABC"[i]
            if letter not in ("A", "B", "C")[: len(d["options"])]:
                return False
            if "ABC".index(letter) != d["answer"]:
                notes = d.get("why_not") or {}
                note = notes.get(letter) or notes.get("ABC".index(letter)) if isinstance(notes, dict) else None
                return self.train_miss(d, f"Not {letter}.", why=note) or True
            if d.get("run") and d.get("show"):
                self.show(d["show"], remember=False)
            self.train_hit()
            return True
        if kind == "blank":
            text = re.sub(r"^fill\s+", "", text, flags=re.I)
            for m in d.get("mistakes", []):
                if " ".join(str(m.get("fill", "\0")).lower().split()) == " ".join(text.lower().split()):
                    return self.train_miss(d, f"Not {text.upper() if len(text) < 12 else 'that'}.", why=m["say"]) or True
            before = re.findall(r"\w+", d["template"].split("____")[0])
            first = re.match(r"(\w+)\s+(.+)", text)
            if before and first and first.group(1).lower() == before[-1].lower():
                text = first.group(2)                                   # typed the word before the gap as well
            if re.fullmatch(r"\w+", text) and re.search(r"[=<>]|\b(like|ilike|is|in|between)\b", str(d.get("fill", "")), re.I) \
                    and " " in str(d.get("fill", "")).strip():
                return self.train_miss(d, why="A column name by itself is not a test. Say what it should be compared with: a column, a sign such as =, and a value.") or True
            query = d["template"].replace("____", text)
            self.say()
            for row in query.strip().split("\n"):
                self.code(row, "   > ", B)
            if not self.show(query, remember=False):
                self.train_wrong += 1
                return True
            self.last_sql = re.sub(r";\s*$", "", query.strip())
            try:
                verdict = self.compare(d["sql"], d.get("ordered", False))
            except duckdb.Error as e:
                return self.say(f" That did not run. {e}\n", R) or True
            self.last_sql = None
            if verdict != "CORRECT":
                return self.train_miss(d, f"It runs, but it is not what was asked: {verdict.replace('WRONG: ', '')}.") or True
            self.train_hit()
            return True
        if kind == "value":
            text = re.sub(r"^(code|answer is|it is|the answer is|answer)\s+", "", text, flags=re.I)
            text = text.strip("'\" =:").rstrip(".!?%").strip("'\" ")
            try:
                want = self.con.execute(d["sql"]).fetchall()[0][0]
            except (duckdb.Error, IndexError):
                return self.wrap("The lock has seized: the records it was cut for are not in the cabinets today. NEXT passes over it.\n", A) or True

            def matches(target):
                try:
                    goal = float(target)
                except (TypeError, ValueError):
                    return str(target).strip().lower() == text.lower()
                number = re.search(r"-?\d[\d,]*(?:\.\d+)?", text)
                if not number:
                    return False
                return abs(float(number.group(0).replace(",", "")) - goal) <= max(0.01, abs(goal) * 1e-6)

            if not matches(want):
                note = None
                for m in d.get("mistakes", []):
                    try:
                        other = m["value"] if "value" in m else self.con.execute(m["sql"]).fetchall()[0][0]
                    except (duckdb.Error, IndexError):
                        continue
                    if matches(other):
                        note = m["say"]
                        break
                return self.train_miss(d, "The lock does not turn.", why=note) or True
            self.beep("lock")
            for frame in ("  ┌───┐", "  │ · │   tk", "  │ ··│   tk tk", "  └─┬─┘   ...click."):
                self.say(frame, D, 0.12)
            self.say(" The lock turns.", B)
            self.train_hit()
            return True
        return False

    def rows(self, sql, ordered=False):
        rows = [tuple(norm(v) for v in r) for r in timed(self.con, lambda: self.con.execute(sql).fetchall())]
        return rows if ordered else sorted(rows, key=key)

    def diagnose(self, d):
        """If the result matches a known beginner mistake, say which."""
        try:
            got = self.rows(self.last_sql, d.get("ordered", False))
            for m in d.get("mistakes", []):
                want = self.rows(m["sql"], d.get("ordered", False))
                if len(got) == len(want) and all(rows_equal(a, b) for a, b in zip(got, want)):
                    return m["say"]
        except duckdb.Error:
            pass
        return None

    CLAUSES = r"\b(SELECT|FROM|(?:LEFT |RIGHT |FULL |CROSS |INNER )?(?:OUTER )?JOIN|WHERE|GROUP BY|HAVING|QUALIFY|ORDER BY|LIMIT)\b"

    def puzzle_pool(self):
        pool = []
        for li, di in DRILLS:
            d = LESSONS[li]["drills"][di]
            sql = " ".join(d.get("sql", "").split()).rstrip(";")
            if d.get("kind", "query") == "value" or not sql or len(re.findall(r"\bselect\b", sql, re.I)) != 1:
                continue
            if not sql.upper().startswith("SELECT") or not (self.drill_done(li, di) or li < 2):
                continue
            cuts = [m.start() for m in re.finditer(self.CLAUSES, sql, re.I)]
            pieces = [sql[a:b].strip() for a, b in zip(cuts, cuts[1:] + [len(sql)])]
            if 3 <= len(pieces) <= 7 and all(p.count("(") == p.count(")") and len(p) <= 78 for p in pieces) and len(set(pieces)) == len(pieces):
                pool.append((d.get("do", "") if d.get("kind", "query") == "query" else "", pieces))
        return pool

    def cmd_puzzle(self, _=None):
        if self.tut is not None:
            return self.say(" \"Orientation first.\"\n", A)
        pool = self.puzzle_pool()
        if not pool:
            return self.say(" The puzzle box is empty. TRAIN first.\n", A)
        do, pieces = random.choice(pool)
        order = list(range(len(pieces)))
        while order == sorted(order):
            random.shuffle(order)
        self.puzzle = {"pieces": pieces, "order": order, "tries": 0}
        self.say("\n Someone has dropped a query and it has come apart. The pieces, in no order:", G)
        if do:
            self.wrap("It should give: " + do, D)
        self.say()
        for n, i in enumerate(order, 1):
            self.say(f"     {n}   {pieces[i]}", B)
        right = [order.index(i) + 1 for i in range(len(order))]
        example = list(range(1, len(order) + 1))
        if example == right:
            example = example[1:] + example[:1]
        self.say(f"\n Type the numbers in the order the query should read, like this (which is not the answer): {' '.join(map(str, example))}", D)
        self.say(" HINT helps. Any other command puts the pieces back in the box.\n", D)

    def puzzle_answer(self, line):
        p = self.puzzle
        nums = [int(x) for x in re.findall(r"\d+", line)]
        if len(nums) == 1 and len(str(nums[0])) == len(p["order"]) <= 9:
            nums = [int(ch) for ch in str(nums[0])]
        if sorted(nums) != list(range(1, len(p["order"]) + 1)):
            return self.say(f" Use each number from 1 to {len(p['order'])} once.\n", A)
        picked = [p["order"][n - 1] for n in nums]
        if picked != sorted(picked):
            p["tries"] += 1
            self.beep("wrong")
            self.say(" The terminal would beep at that.", R)
            first_bad = next(k for k, v in enumerate(picked) if v != k)
            if p["tries"] >= 2:
                self.wrap(f"Position {first_bad + 1} is the first one out of place. The order never changes: SELECT, FROM, JOIN, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT.", A)
            return self.say(" Try another order. (PUZZLE deals a different one.)\n", D)
        self.puzzle = None
        self.beep("drill")
        self.say()
        for piece in p["pieces"]:
            self.code(piece, "   > ", B, 0.04)
        self.show(" ".join(p["pieces"]), remember=False)
        self.state["puzzles"] = self.state.get("puzzles", 0) + 1
        play.save(self.state, self.cases)
        self.say(f" ✔ It holds together and it runs. Puzzles solved: {self.state['puzzles']}.  PUZZLE for another.\n", B)
        self.shift_tick()

    # ---------- Star, the built-in assistant ----------

    def star_on(self):
        return star is not None and not self.state.get("settings", {}).get("star_off")

    def star_say(self, text, colour=None):
        self.wrap(f"✱ Star: \"{text}\"", colour or A)

    def star_remark(self, kind, once=False):
        """An unsolicited remark, if Star is not muted."""
        if not self.star_on() or (once and kind in self.star_seen) or self.tut is not None:
            return
        self.star_seen.add(kind)
        self.star_say(star.line(kind))

    def star_meet(self):
        if star is None or self.state.get("star_met"):
            return
        self.state["star_met"] = True
        self.say()
        for part in star.INTRO:
            self.wrap(part, A if part.startswith('"') else D)
        self.say()

    def cmd_star(self, arg=None):
        if star is None:
            return self.say(" The assistant chip is missing from this terminal.\n", D)
        arg = (arg or "").strip().lower()
        cfg = self.state.setdefault("settings", {})
        if arg in ("off", "quiet", "mute", "hush"):
            cfg["star_off"] = True
            play.save(self.state, self.cases)
            self.star_say(star.line("off"))
            return self.say(" (STAR ON brings the remarks back. STAR, WHAT and QUIZ still work.)\n", D)
        if arg in ("on", "back", "unmute"):
            cfg["star_off"] = False
            play.save(self.state, self.cases)
            self.star_say(star.line("on"))
            return self.say()
        if arg:
            return self.cmd_what(arg)
        if self.tut is not None:
            step = self.step()
            if step.get("match") and step["kind"] in ("slip", "fix"):
                n = self.star_step["tut"] = self.star_step.get("tut", 0) + 1
                if n == 1:
                    self.star_say(star.ingredients(step["match"], basics=True))
                elif n >= 3:
                    self.star_say("The gap wants a column name, and the quotes want its value spelt exactly as the cabinet spells it, capitals and all. PEEK the column and copy what you see. That is all the help there is; the rest is typing.")
                    return self.say()
                else:
                    tables = [r[0] for r in self.con.execute("show tables").fetchall()]
                    self.star_say("The shape of one that works. The gaps are yours to fill:")
                    self.code(star.skeleton(step["match"], tables), "     ", B)
                return self.say(" STAR again for the next step.\n" if n == 1 else "\n", D)
            self.star_say("The Registrar is still talking. I never interrupt a lanyard. Do the step on screen, or SKIP ALL.")
            return self.say()
        if self.puzzle:
            first = self.puzzle["order"].index(0) + 1
            self.star_say(f"SELECT goes first, and that is piece {first}. Then FROM, any JOIN, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT. It is always that order. Always.")
            return self.say()
        if self.train is None:
            self.star_say(star.line("upstairs"))
            c = self.case
            lessons = CASE_LESSONS.get(c["id"]) if c else None
            if lessons:
                self.star_say(f"What I may say: lesson{'s' if len(lessons) > 1 else ''} {', '.join(map(str, lessons))} in the basement cover{'' if len(lessons) > 1 else 's'} what this folder needs. TRAIN, then LESSON {lessons[0]}.")
            return self.say(" WHAT <word> explains a term. HINT buys a real pointer.\n", D)
        lesson, d, did = self.drill()
        kind = d.get("kind", "query")
        step = self.star_step[did] = self.star_step.get(did, 0) + 1
        if step >= 2:                        # the first step is free; after that the drill counts as shaky
            self.shaky()
            play.save(self.state, self.cases)
        if kind == "choice":
            wrong = [i for i in range(len(d["options"])) if i != d["answer"]]
            if step == 1:
                letter = "ABC"[wrong[-1]]
                why = (d.get("why_not") or {}).get(letter, "")
                self.star_say(f"I will not pick for you. I will cross one out: it is not {letter}. {why}".strip())
            else:
                self.star_say("Two left, and I already did half the work. Read the query one clause at a time and say out loud what each clause does. Yes, out loud.")
        elif kind == "blank":
            if step <= 2:
                self.star_say(star.blank_hint(d.get("fill", ""), step))
            else:
                self.star_say("The Chalk Keeper's note, since you insist: " + d.get("tip", "there is no note. Go with your instinct."))
        else:
            ref = d["sql"]
            if step == 1:
                self.star_say(star.ingredients(ref, basics=self.train is not None and self.train < 7))
                if self.last_sql:
                    for note in star.compare(self.last_sql, ref):
                        self.star_say(note)
            elif step == 2:
                tables = [r[0] for r in self.con.execute("show tables").fetchall()]
                self.star_say("The shape of one that works. The gaps are yours to fill:")
                self.code(star.skeleton(ref, tables), "     ", B)
                if kind == "value":
                    self.star_say("Run yours, read the answer off the screen, type it by itself.")
            elif step == 3:
                self.star_say("The Chalk Keeper's note, since you insist: " + d.get("tip", "there is no note."))
            else:
                self.star_say("That was all three steps. After me there is only ANSWER, and you know how I feel about ANSWER.")
        self.say((" STAR again for the next step." if step < 3 and kind != "choice" else "") + "\n", D)

    def cmd_what(self, arg=None):
        if star is None:
            return self.say(" The assistant chip is missing from this terminal.\n", D)
        if not arg or not arg.strip(" ?"):
            terms = sorted(star.GLOSSARY, key=lambda t: (star.GLOSSARY[t][0], t))
            self.star_say("Words I can explain, roughly in the order you will meet them:")
            self.wrap(", ".join(t.upper() for t in terms), G, "     ")
            return self.say(" WHAT HAVING, WHAT JOIN, and so on. Also WHAT HOUSE MONEY and WHAT OUTSIDE MONEY.\n", D)
        if re.match(r"\s*(do|should|can|now|next|to|am|is this)\b", arg, re.I):
            if self.tut is not None or self.train is not None:
                return self.cmd_hint()
            return self.cmd_help()
        if star.word(arg):
            self.star_say(star.word(arg))
            return self.say()
        term = star.lookup(arg)
        if not term:
            self.star_say(star.line("unknown_word"))
            return self.say()
        lesson, _, text, example = star.GLOSSARY[term]
        self.star_say(text)
        self.code(example, "     ", B)
        self.say(f" (Lesson {lesson} in the Training Room.)\n", D)

    def cmd_quiz(self, _=None):
        if star is None:
            return self.say(" The assistant chip is missing from this terminal.\n", D)
        if self.tut is not None:
            return self.say(" \"Orientation first.\"\n", A)
        done = {li for li, di in DRILLS if self.drill_done(li, di)}
        reached = max(done) + 1 if done else 1
        self.quiz = {"q": star.quiz(reached), "i": 0, "score": 0}
        self.say()
        n = len(self.quiz["q"])
        self.star_say(f"{n} question{'s' if n != 1 else ''} on words from {'lessons 1 to ' + str(reached) if reached > 1 else 'lesson 1'}. I describe, you name it. A, B or C. Anything else and I assume you fled.")
        self.quiz_show()

    def quiz_show(self):
        clue, options, _ = self.quiz["q"][self.quiz["i"]]
        self.say(f"\n   {self.quiz['i'] + 1} of {len(self.quiz['q'])}.  {clue}", A)
        self.say("        " + "     ".join(f"{letter}) {o}" for letter, o in zip("ABC", options)) + "\n", G)

    def quiz_answer(self, letter):
        q = self.quiz
        clue, options, right = q["q"][q["i"]]
        if "ABC".index(letter) == right:
            q["score"] += 1
            self.beep("drill")
            self.say(f" ✔ {options[right]}.", B)
        else:
            self.beep("wrong")
            self.say(f" ✘ {options[right]}. You said {options['ABC'.index(letter)]}, which is a different word with a different job.", R)
        q["i"] += 1
        if q["i"] < len(q["q"]):
            return self.quiz_show()
        score, self.quiz = q["score"], None
        self.state["quiz_best"] = max(self.state.get("quiz_best", 0), score)
        play.save(self.state, self.cases)
        self.say()
        self.star_say(star.QUIZ_VERDICT.get(score, f"{score}. Noted."))
        self.say(f" Best so far: {self.state['quiz_best']}.  QUIZ for another round.\n", D)

    def cmd_review(self, _=None):
        if self.tut is not None:
            return self.say(" \"Orientation first.\"\n", A)
        done = [i for i, (li, di) in enumerate(DRILLS) if self.drill_done(li, di)]
        due = sorted(self.due()[:5])
        if not due and len(done) < 3:
            return self.say(" Nothing to review yet. TRAIN first; REVIEW draws from drills you have done.\n", A)
        if not self.review:
            self.review_from = self.train
        self.review_due = bool(due)
        self.review = due or random.sample(done, 3)
        self.review_total, self.review_held, self.review_answered = len(self.review), 0, 0
        self.say()
        if due:
            self.wrap(("" if self.train is not None else "You go down to the basement. ")
                      + f"The Chalk Keeper has left {count(len(due), 'old one')} on a corner of the board: "
                      + ("drills" if len(due) > 1 else "a drill") + " you have done before, due back today. No blackboard and no XP. "
                      "What holds moves further off; what slips returns tomorrow.", G)
        else:
            self.say(" " + ("The Chalk Keeper wipes a corner of the board for a warm-up." if self.train is not None else "You go down for a warm-up.")
                     + " Nothing is due back, so: three drills you have seen before, no blackboard.", G)
        self.train, self.train_wrong, self.last_sql = self.review[0], 0, None
        self.say(" (LESSON shows the blackboard if you need it. UP leaves.)\n", D)
        self.train_show(brief=True)

    def review_next(self):
        self.review.pop(0)
        self.train_wrong, self.last_sql = 0, None
        if not self.review:
            self.review = None
            back = getattr(self, "review_from", None)
            tally = ""
            if getattr(self, "review_due", False) and self.review_answered:
                tally = f" {self.review_held} of {self.review_total} held."
                more = len(self.due())
                if more:
                    tally += f" ({count(more, 'more old one').capitalize()} can wait for another day, or for WARMUP.)"
            self.say("\n That is the warm-up." + tally if self.review_answered else "\n Nothing answered, so nothing moves. The board keeps it all for later.", A)
            if self.review_answered:
                self.state["warmed"] = play.today().isoformat()
                play.save(self.state, self.cases)
                self.shift_tick()
            if back is not None:
                self.train = self.train_first_open(back) if self.train_first_open(back) is not None else back
                self.say(" Back to where you were.\n", A)
                return self.train_show(brief=True)
            self.train = None
            self.say(" You climb back up to your desk.", A)
            c = self.case
            if c:
                self.say(f" On your desk: case {c['id']}, \"{c['title']}\". Type CASE, or TRAIN for new drills.\n", D)
            return
        self.train = self.review[0]
        self.say()
        self.train_show(brief=True)

    def train_move(self, start):
        self.train_wrong, self.last_sql = 0, None
        prev_lesson = DRILLS[self.train][0]
        nxt = self.train_first_open(start % len(DRILLS))
        if nxt is None and start < len(DRILLS):
            nxt = start                 # everything is done: going over old ground, in order
        if nxt is None:
            self.train = None
            self.wrap("\nThe blackboard is full. That is the whole Training Room. You climb the stairs back to your desk. Type CASE.\n", A)
            return
        self.train = nxt
        self.say()
        self.train_show(brief=DRILLS[nxt][0] == prev_lesson)

    def cmd_lessons(self, _=None):
        self.say()
        for li, lesson in enumerate(LESSONS):
            n = sum(self.drill_done(li, k) for k in range(len(lesson["drills"])))
            bar = "█" * n + "░" * (len(lesson["drills"]) - n)
            self.say(f"   {li + 1:>2}  {lesson['title']:<52} {bar:<10} {self.stars(li)}", D if n == len(lesson["drills"]) else G)
        if self.state.get("best_combo"):
            self.say(f"\n   Longest roll without a slip: {self.state['best_combo']}.   Puzzles solved: {self.state.get('puzzles', 0)}.", D)
        if self.due():
            self.say(f"\n   Due back on the board: {count(len(self.due()), 'old drill')}. WARMUP takes up to five.", A)
        self.say(f"\n   {self.n_done()} of {len(DRILLS)} drills done. LESSON <number> jumps to one." + ("" if self.train is not None else " TRAIN goes down.") + "\n", D)

    def cmd_lesson(self, arg=None):
        if self.train is None:
            return self.say(" The blackboard is in the basement. Type TRAIN to go down.\n", A)
        if arg and arg.strip().isascii() and arg.strip().isdigit() and 1 <= int(arg) <= len(LESSONS):
            li = int(arg) - 1
            self.review = None
            there = [i for i, (l, d) in enumerate(DRILLS) if l == li]
            if not there:
                return self.say(f" Lesson {li + 1} is wiped off the board for now: today's records do not support it.\n", A)
            opens = [i for i in there if not self.drill_done(*DRILLS[i])]
            self.train = opens[0] if opens else there[0]
            self.train_wrong, self.last_sql = 0, None
        elif arg and arg.strip():
            return self.say(f" Lessons are numbered 1 to {len(LESSONS)}.\n", A)
        self.train_show()

    def cmd_sheet(self, _=None):
        self.say()
        met = [li for li, lesson in enumerate(LESSONS) if any(self.drill_done(li, k) for k in range(len(lesson["drills"])))]
        if self.train is not None:
            met.append(DRILLS[self.train][0])
        last = max(met) if met else 0
        for li, lesson in enumerate(LESSONS[: last + 1]):
            self.say(f" {li + 1}. {lesson['title']}", A)
            for line in lesson["pattern"].split("\n"):
                self.say("      " + line, G)
        if last + 1 < len(LESSONS):
            self.say(f"\n ({len(LESSONS) - last - 1} more lessons will add their patterns here as you reach them.)", D)
        self.say("\n Order of the parts: SELECT · FROM · JOIN · WHERE · GROUP BY · HAVING · ORDER BY · LIMIT\n", B)

    def cmd_answer(self, _=None):
        if self.train is None:
            return self.say(" ANSWER only works in the Training Room. Upstairs, it is HINT or GIVE UP.\n", A)
        _, d, _ = self.drill()
        self.slip()
        self.train_wrong += 1
        self.star_remark("answer")
        kind = d.get("kind", "query")
        if kind == "choice":
            return self.wrap(f"It is {'ABC'[d['answer']]}. {d.get('why', '')} Type the letter to move on.\n", A)
        if kind == "blank":
            piece = d.get("fill")
            if piece:
                return self.wrap(f"The missing piece is: {piece}   Type it in to see it run.\n", A)
        self.say(" One query that works (there are others):\n", D)
        for row in d["sql"].strip().split("\n"):
            self.code(row, "     ", B)
        if kind == "value":
            return self.say("\n Run it, read the answer off the screen, and type that.\n", D)
        self.say("\n Type it in yourself, then SUBMIT. Typing it is how it sticks.\n", D)

    def cmd_next(self, _=None):
        if self.train is None:
            return self.say(" Nothing to pass over.\n", D)
        self.say(" Left for later.", D)
        if self.review is not None:
            return self.review_next()
        self.train_move(self.train + 1)

    def cmd_up(self, _=None):
        if self.train is None:
            self.say(" You are already at your desk. TRAIN goes down to the basement.\n", D)
            return False
        self.train = self.review = None
        self.last_sql = self.last_case = None
        self.say("\n You climb back up to the Registry. The basement key stays in your pocket.", G)
        c = self.case
        if c:
            self.say(f" On your desk: case {c['id']}, \"{c['title']}\". Type CASE. (TRAIN goes back down.)\n", A)

    def cmd_tutorial(self, _=None):
        self.train = None
        self.tut = 0
        while self.tut in self.off_steps:
            self.tut += 1
        if self.tut >= len(TUTORIAL):
            self.tut = None
            return self.say(" \"The induction is being re-filed. Come back another day.\"\n", A)
        self.tut_skipped = False
        self.last_sql = self.last_case = None
        self.state["tutorial"] = self.tut
        self.say("\n The Registrar reappears, as if summoned by paperwork.", G)
        self.tut_show()

    def tut_skip(self, everything):
        if everything:
            return self.tut_finish(completed=False)
        self.say(" \"Moving on.\"", D)
        self.tut_skipped = True
        self.tut_next()

    # ---------- commands ----------

    def art(self):
        art = self.place().get("art")
        if art:
            self.say()
            for line in art.strip("\n").split("\n"):
                self.say("      " + line, D, 0.02)

    def cmd_look(self, arg=None):
        if arg and arg.strip():
            return self.cmd_examine(arg)
        extra = self.place().get("look_extra")
        extra = " " + random.choice(extra) if extra else ""
        things = ", ".join(sorted(self.place().get("things", {})))
        if self.train is not None:
            self.art()
            self.say(f"\n {BASEMENT[0]}: {BASEMENT[1]}", B)
            self.wrap(BASEMENT[2] + extra)
            if things:
                self.wrap(f"You could EXAMINE: {things}.", D)
            self.who_is_here()
            self.say()
            return self.train_show(brief=True)
        floor, room, desc = FLOORS[min(self.lvl, 4)]
        self.art()
        self.say(f"\n {floor}: {room}", B)
        self.wrap(desc + extra)
        if things:
            self.wrap(f"You could EXAMINE: {things}. Someone is here to TALK to.", D)
        self.who_is_here()
        c = self.case
        if c is None:
            self.wrap("\nYour in-tray is empty. " + play.finale(self.state, self.cases), A)
        elif c["boss"]:
            self.wrap(f"\nA red folder has appeared on your desk, stamped PRIORITY. It is case {c['id']}: \"{c['title']}\". Close it and the lift will take you up.", A)
        else:
            self.wrap(f"\nA folder sits in your in-tray: case {c['id']}, \"{c['title']}\".", A)
        self.say()

    def cmd_examine(self, arg=None):
        word = re.sub(r"^(at|the|a|an)\s+", "", re.sub(r"^(at|the)\s+", "", (arg or "").strip().lower())).strip(" .")
        here = self.place()
        things = here.get("things", {})
        if not word:
            return self.wrap(f"Examine what? Here there is: {', '.join(sorted(things)) or 'not much'}.\n", A)
        name = self.regular(word)
        if name:
            return self.portrait(name)
        npc = here.get("npc", {})
        if word in [a.lower() for a in npc.get("aka", [])] or word == npc.get("name", "").lower().replace("the ", ""):
            return self.wrap(npc.get("desc", "") + "\n")
        for name, t in things.items():
            if word == name or word in [a.lower() for a in t.get("aka", [])] or word.rstrip("s") == name.rstrip("s"):
                return self.cmd_atlas() if t["text"] == "atlas" else self.wrap(t["text"] + "\n")
        carried = self.item_text(word.split()[-1])
        if carried:
            return self.wrap(carried + "\n")
        self.wrap(f"You see no {word} worth examining here. There is: {', '.join(sorted(things)) or 'not much'}.\n", D)

    def cmd_inventory(self, _=None):
        items = self.state.get("items", [])
        self.say()
        self.wrap("You are carrying: " + (", ".join(items) if items else "a badge, and a growing sense of the order of clauses") + ".")
        if self.state["badges"]:
            self.wrap("Pinned to your lanyard: " + ", ".join(self.state["badges"]) + ".", D)
        got = sum(1 for l in LESSONS if l.get("quest", {}).get("item") in items)
        mark = ["◉" if l.get("quest", {}).get("item") in items else "○" for l in LESSONS]
        self.say(f" The shelf above the blackboard:  {''.join(mark[:17])}   {mark[:17].count('◉')} of {len(mark[:17])}", A if got else D)
        if len(mark) > 17:
            self.say(f" For your desk upstairs:          {''.join(mark[17:])}   {mark[17:].count('◉')} of {len(mark[17:])}", A if "◉" in mark[17:] else D)
        if 3 <= got < len(LESSONS):
            self.wrap("The things you have found are starting to look like they belong together.", D)
        if items:
            self.say(" EXAMINE <item> for a closer look.", D)
        self.say()

    def item_text(self, word):
        for lesson in LESSONS:
            q = lesson.get("quest", {})
            name = q.get("item", "")
            if name in self.state.get("items", []) and len(word) > 2 and word not in ("the", "for", "and", "pair", "roll", "jar", "bowl", "packet", "family") \
                    and word in re.sub(r"[^a-z ]", "", name.lower()).split():
                return q.get("item_text") or f"It is {name}."
        return None

    def regulars_here(self):
        """The visitors on this floor. During the orientation they are kept in the corridor."""
        spot = "basement" if self.train is not None else min(self.lvl, 4)
        return [] if self.tut is not None else [n for n, c in regulars.ABOUT.items() if c["where"] == spot]

    def regular(self, word):
        word = re.sub(r"^(to|with|the|a)\s+", "", re.sub(r"^(to|with)\s+", "", (word or "").strip().lower())).strip(" .?!")
        for name in self.regulars_here():
            if word and (word == name.lower().replace("the ", "").strip(".") or word in regulars.ABOUT[name]["aka"]):
                return name
        return None

    def who_is_here(self):
        here = self.regulars_here()
        if here:
            self.wrap(f"Not on the staff, and here anyway: {' and '.join(here)}. TALK TO {regulars.ABOUT[here[0]]['aka'][0].upper()}, for instance.", A)

    def portrait(self, name):
        self.say()
        for line in half_blocks(portraits.rows(name)):
            self.say("      " + line, "", 0.02)
        self.say()
        self.wrap(regulars.ABOUT[name]["desc"] + "\n")

    def cmd_talk(self, arg=None):
        npc = self.place().get("npc")
        if self.tut is not None and self.step().get("talk"):
            return self.wrap("The Registrar: \"" + self.step()["talk"] + "\"\n", G)
        name = self.regular(arg)
        if name:
            return self.talk_regular(name)
        away = None if self.tut is not None else next((n for n, c in regulars.ABOUT.items() if (arg or "").strip().lower().removeprefix("to ").removeprefix("the ") in c["aka"][:2]), None)
        if away:
            return self.wrap(f"{away} is not on this floor. The building is large and the regulars keep no hours. LOOK says who is here.\n", D)
        if not npc:
            return self.say(" Nobody answers.\n", D)
        c = self.case
        if self.train is not None:
            key = "talk_stuck" if self.train_wrong >= 2 else "talk_idle"
        elif c is None or (c["level"] < self.lvl):
            key = "talk_done"
        elif self.state["cases"].get(c["id"], {}).get("attempts", 0) >= 3:
            key = "talk_stuck"
        else:
            key = "talk_boss" if c["boss"] else "talk_idle"
        lines = npc.get(key) or npc.get("talk_idle") or ["..."]
        fresh = [x for x in lines if x != getattr(self, "last_talk", None)] or lines
        line = self.last_talk = random.choice(fresh)
        self.wrap(f"{npc['name'][0].upper() + npc['name'][1:]}: \"{line}\"", G)
        lessons = CASE_LESSONS.get(c["id"]) if c and key == "talk_stuck" and self.train is None else None
        if lessons:
            self.wrap(f"\"For this one, lesson{'s' if len(lessons) > 1 else ''} {', '.join(map(str, lessons))} in the basement would not hurt.\"", A)
        self.say()

    def talk_regular(self, name):
        """A word with one of the visitors. The first time comes with a portrait and an autograph."""
        who, book = regulars.ABOUT[name], self.state.setdefault("autographs", [])
        first = name not in book
        if first:
            self.portrait(name)
        fresh = [x for x in who["lines"] if x != getattr(self, "last_talk", None)]
        line = self.last_talk = random.choice(fresh)
        self.wrap(f"{name}: \"{line}\"", G)
        if first:
            book.append(name)
            play.save(self.state, self.cases)
            self.wrap(f"\nBefore you can ask, your autograph book has been signed: {who['sign']}", A)
            self.say(f" That makes {len(book)} of {len(regulars.ABOUT)}. AUTOGRAPHS opens the book.", D)
            if len(book) == len(regulars.ABOUT):
                self.wrap("The last page is full. The book closes by itself, with a small fanfare on a keytar. Three notes of it.", A)
        self.say()

    def cmd_autographs(self, _=None):
        book = [n for n in self.state.get("autographs", []) if n in regulars.ABOUT]
        self.say(f"\n AUTOGRAPHS   {len(book)} of {len(regulars.ABOUT)}", B)
        for name in book:
            self.wrap(f"{name}: {regulars.ABOUT[name]['sign']}", G)
        if len(book) < len(regulars.ABOUT):
            blank = len(regulars.ABOUT) - len(book)
            self.wrap(f"{'The rest of the pages are' if blank > 1 else 'One page is still'} blank. The regulars are spread over all floors and the basement, two to each. "
                      "LOOK says who is about, and TALK TO <name> does the rest.", D)
        self.say()

    def cmd_map(self, _=None):
        here = "B" if self.train is not None else min(self.lvl, 4)
        self.say()
        self.say("            ┌─────────────────────────────────┐", D, 0.02)
        for n in (4, 3, 2, 1, 0):
            name = f"{FLOORS[n][0]}: {FLOORS[n][1]}"
            cases = [c for c in self.cases.values() if c["level"] == n]
            closed = sum(play.done(self.state, c["id"]) for c in cases)
            tag = "locked" if n > self.lvl else f"{closed}/{len(cases)} closed"
            mark = "  ◄ you are here" if here == n else ""
            self.say(f"        {n}   │ {name:<31} │ {tag}{mark}", G if n <= self.lvl else D, 0.02)
            self.say("            ├─────────────────────────────────┤" if n else "         ═══╧═════════════════════════════════╧═══", D, 0.02)
        mark = "  ◄ you are here" if here == "B" else ""
        self.say(f"        B   │ {'BASEMENT: THE TRAINING ROOM':<31} │ {self.n_done()}/{len(DRILLS)} drills{mark}", G, 0.02)
        self.say("            └─────────────────────────────────┘", D, 0.02)
        self.say()
        self.wrap("TRAIN goes down. UP comes back. The lift goes up when a floor's priority folder is closed.\n", D)

    def cmd_atlas(self, _=None):
        self.say("\n                        THE WORLD, AS FILED", A)
        for line in world.ATLAS_MAP.strip("\n").split("\n"):
            self.say(line, G, 0.02)
        self.say()
        for line in world.ATLAS:
            self.wrap(line)
        self.say()

    def cmd_peek(self, arg=None):
        parts = (arg or "").replace(".", " ").replace(",", " ").split()
        tables = {r[0].lower(): r[0] for r in self.con.execute("show tables").fetchall()}
        if not parts or parts[0] not in tables:
            return self.wrap("PEEK loans shows a few records of a cabinet. PEEK loans Status shows which values a column holds, and how often. TABLES lists the cabinets.\n", A)
        table = tables[parts[0]]
        if len(parts) == 1:
            return bool(self.show(f"SELECT * FROM {table} LIMIT 5", remember=False))
        cols = {r[0].lower(): r[0] for r in self.con.execute(f"DESCRIBE {table}").fetchall()}
        if parts[1] not in cols:
            return self.wrap(f"{table} has no column called {parts[1]}. DESCRIBE {table} lists them.\n", A)
        col = cols[parts[1]]
        return bool(self.show(f'SELECT "{col}", count(*) AS records FROM {table} GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 25', remember=False))

    def cmd_sound(self, _=None):
        self.sound = not self.sound
        self.state["settings"]["sound"] = self.sound
        play.save(self.state, self.cases)
        note = "" if os.name == "nt" or not self.sound else " Off Windows that means the terminal bell, on the big moments only."
        self.say(f" Sound {'on' if self.sound else 'off'}.{note}\n", D)
        self.beep("drill")

    def cmd_theme(self, arg=None):
        name = (arg or "").strip()
        if name not in THEMES:
            return self.say(f" THEME {' | '.join(THEMES)}\n", A)
        set_theme(name)
        self.state["settings"]["theme"] = name
        play.save(self.state, self.cases)
        self.say(f" The phosphor settles into {name}.\n")

    def cmd_case(self, _=None):
        if self.tut is not None:
            return self.say(" The Registrar puts a hand on the folder. \"After orientation.\" (SKIP ALL if you insist.)\n", A)
        if self.train is not None:
            self.cmd_up()
        arg = (_ or "").strip()
        if arg.isdigit():
            want = self.cases.get(arg.zfill(3))
            if not want:
                return self.say(f" There is no case {arg}.\n", A)
            if want["level"] > self.lvl:
                return self.say(f" Case {want['id']} is on a floor your badge does not open yet.\n", A)
            if play.done(self.state, want["id"]):
                return self.say(f" Case {want['id']} is closed. CASES shows what is still open.\n", A)
            if play.away(self.state, want):
                return self.wrap("The folder is not on the board. A slip in its place reads: \""
                                 + play.WITHHELD.format(id=want["id"]) + "\"\n", A)
            self.chosen, self.last_sql = want["id"], None
        elif arg:
            return self.say(" CASE reads the folder on your desk. CASE 4 pulls case 004 from the board.\n", A)
        c = self.case
        if c is None:
            return self.wrap(play.finale(self.state, self.cases), A)
        text = c["file"].read_text(encoding="utf-8")
        text = re.sub(r"\nWrite your query in .*$", "", text.strip(), flags=re.S)
        self.say()
        self.rule(A if c["boss"] else D)
        for line in reflow(text):
            if line.startswith("# "):
                self.say(" " + line[2:].upper(), B)
            elif line.startswith("## "):
                self.say(" " + line[3:].upper(), A)
            elif line.startswith("*") and line.endswith("*"):
                self.say(" " + line.strip("*"), D)
            else:
                lead = re.match(r"\d+\. |", line).group(0)          # a numbered item hangs under its own text
                self.wrap(line.replace("`", "").replace("**", ""), G, hang=len(lead))
        self.rule(A if c["boss"] else D)
        used = self.state["cases"].get(c["id"], {}).get("hints", 0)
        for i in range(used):
            self.wrap(f"Hint {i + 1}: {c['hints'][i]}", A)
        lessons = CASE_LESSONS.get(c["id"])
        if lessons:
            self.wrap(f"Rusty? Lesson{'s' if len(lessons) > 1 else ''} {', '.join(map(str, lessons))} in the Training Room cover{'' if len(lessons) > 1 else 's'} what this needs (TRAIN, then LESSON {lessons[0]}).", D)
        self.say(" Query the cabinets, then type SUBMIT when the result on screen is your answer.\n", D)

    def cmd_cases(self, _=None):
        self.say()
        for n in sorted({c["level"] for c in self.cases.values()}):
            self.say(f" {FLOORS[n][0]} · {play.RANKS[n]}", B)
            for c in (c for c in self.cases.values() if c["level"] == n):
                if n > self.lvl:
                    self.say(f"   {c['id']}  ░░░░░░░░░░░░░░░░  locked", D)
                    continue
                st = self.state["cases"].get(c["id"])
                mark = {"solved": f"SOLVED  {st['xp']} XP", "revealed": "revealed"}.get(st["status"], "open") if st else "open"
                if play.away(self.state, c):
                    mark = "with Records, re-filing"
                self.say(f"   {c['id']}  {('[BOSS] ' if c['boss'] else '') + c['title']:<40} {mark}", G if mark == "open" else D)
        self.say("\n CASE <number> pulls any open case from the board onto your desk.\n", D)

    def cmd_status(self, _=None):
        st = self.state
        self.rule()
        self.say(f"  {play.RANKS[min(self.lvl, 5)].upper()}   ·   {FLOORS[min(self.lvl, 4)][0]}   ·   {play.total_xp(st)} XP   ·   streak {play.streak(st)}", B)
        self.wrap(f"Badges: {', '.join(st['badges']) or 'none yet'}", G, "  ")
        if play.shift_days(st) or st.get("recalls"):
            self.say(f"  {self.shift_tally().rstrip('.')}   ·   old drills recalled: {st.get('recalls', 0)}", D)
        self.rule()
        self.say()

    @staticmethod
    def cell(v):
        if v is None:
            return "NULL"
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, float):
            return f"{v:.6f}".rstrip("0").rstrip(".") if abs(v) < 1e15 else str(v)
        return " ".join(str(v).split())

    def table(self, cols, rows, cap=40):
        """Print a result: column names, the rows, and a line saying how much there is."""
        total = len(rows)
        shown = rows[:cap]
        numeric = [all(isinstance(r[j], (int, float)) or r[j] is None for r in shown) and any(r[j] is not None for r in shown)
                   for j in range(len(cols))]
        cols = [re.sub(r"^count_star\(\)$", "count(*)", str(c)) for c in cols]
        cells = [[self.cell(v) for v in r] for r in shown]
        widths = [min(44, max([len(str(c))] + [len(row[j]) for row in cells])) for j, c in enumerate(cols)]
        room = max(shutil.get_terminal_size((100, 40)).columns, 60) - 3
        keep = list(range(len(cols)))
        if sum(w + 3 for w in widths) + 1 > room and len(cols) > 2:      # too wide: first columns, a gap, the last one
            keep, used = [], 1 + widths[-1] + 3 + 4
            for j in range(len(cols) - 1):
                if used + widths[j] + 3 > room:
                    break
                keep.append(j)
                used += widths[j] + 3
            keep = (keep or [0]) + [None, len(cols) - 1]

        def fit(text, j):
            text = text if len(text) <= widths[j] else text[: widths[j] - 1] + "…"
            return text.rjust(widths[j]) if numeric[j] else text.ljust(widths[j])

        def line(left, mid, right, fill=None, row=None):
            parts = []
            for j in keep:
                if j is None:
                    parts.append("─" if fill else "…")
                elif fill:
                    parts.append("─" * widths[j])
                else:
                    parts.append(fit(row[j], j) if row is not None else str(cols[j])[: widths[j]].center(widths[j]))
            pad = "─" if fill else " "
            return left + pad + (pad + mid + pad).join(parts) + pad + right

        out = [line("┌", "┬", "┐", fill=True), line("│", "│", "│"), line("├", "┼", "┤", fill=True)]
        out += [line("│", "│", "│", row=row) for row in cells]
        out.append(line("└", "┴", "┘", fill=True))
        foot = f"  {total} row{'s' if total != 1 else ''}" + (f" (first {cap} shown)" if total > cap else "")
        foot += f" · {len(cols)} column{'s' if len(cols) != 1 else ''}" + (f" ({len(keep) - 1} shown)" if None in keep else "")
        sys.stdout.write(G + "\n".join(out) + "\n" + X + D + foot + X + "\n")
        if total == 0:
            self.say(" No records passed. That is an answer, not an error.", D)

    def cmd_tables(self, _=None):
        self.show("SELECT table_name AS cabinet, estimated_size AS records, column_count AS columns "
                  "FROM duckdb_tables() ORDER BY table_name", remember=False)

    def cmd_describe(self, arg=None):
        name = (arg or "").strip(" ;")
        if not name.isidentifier():
            self.say(" Describe which cabinet? Try TABLES, then DESCRIBE loans.\n", A)
            return False
        try:
            cols = self.con.execute(f"DESCRIBE {name}").fetchall()
        except duckdb.Error:
            self.say(f" There is no cabinet called {name}. TABLES lists the twenty-five that exist.\n", A)
            return False
        plain = {"VARCHAR": "text", "BIGINT": "whole number", "INTEGER": "whole number", "DOUBLE": "number",
                 "BOOLEAN": "true / false", "DATE": "date", "TIMESTAMP": "date and time"}
        rows = []
        for col, kind, *_ in cols:
            example = self.con.execute(f'SELECT "{col}" FROM {name} WHERE "{col}" IS NOT NULL LIMIT 1').fetchall()
            text = self.cell(example[0][0]) if example else "(always empty)"
            rows.append((col, plain.get(kind, kind.lower()), text if len(text) <= 34 else text[:33] + "…"))
        self.table(["column", "holds", "for example"], rows, cap=60)
        self.say()
        return True

    def show(self, sql, remember=True):
        sql = re.sub(r";\s*(--[^\n]*)?\s*$", "", sql.strip())  # final semicolon and any comment after it
        first = (re.sub(r"--[^\n]*", "", sql).split() or [""])[0].lower()
        if first in BLOCKED:
            return self.say(" The terminal is read-only. Somebody upstairs has met people like you before.\n", D)
        try:
            rel = self.con.sql(sql)
            if rel is None:
                return self.say(" Done.\n", D)
            cap = 12 if self.tut is not None else 20 if self.train is not None else 40
            rows = timed(self.con, rel.fetchall)
            if any(isinstance(v, str) and "\n" in v for r in rows[:3] for v in r):
                sys.stdout.write(G + "\n".join(str(v) for r in rows for v in r if isinstance(v, str) and "\n" in v) + X + "\n")
            else:
                self.table(rel.columns, rows, cap)
        except duckdb.Error as e:
            self.say(" The terminal beeps.", R)
            text = re.split(r"\n\s*Candidate (functions|bindings)", str(e).strip())[0].strip().split("\n")
            self.say(" " + "\n ".join(text[:8]), R)
            return self.wrap(self.explain(str(e), sql) + "\n", A)
        if remember:
            self.last_sql, self.last_case = sql, self.case["id"] if self.case else None
            self.from_file = False
            if self.train is not None:
                if re.match(r"select\s+\*", sql, re.I):
                    self.star_remark("select_star", once=True)
                kind = self.kind()
                self.say({"value": " When you can read the answer off that, type it by itself.\n",
                          "blank": " (The gap only needs the missing piece.)\n",
                          "choice": " (This one is answered A, B or C.)\n"}.get(kind, " SUBMIT if that is what the drill asked for.\n"), D)
            elif self.tut is None:
                self.say(" Type SUBMIT to hand this in as your answer.\n", D)
        return True

    @staticmethod
    def explain(err, sql=""):
        """One plain sentence about the commonest errors."""
        e = err.lower()
        if "interrupt" in e:
            return ("The terminal stopped that query after half a minute. The usual causes: a recursive query with nothing to "
                    "end it, or two cabinets joined with no ON, so every record met every other.")
        if "memory" in e or "temp" in e and "size" in e:
            return "That query asked for more room than the terminal has. Something in it multiplies: look for a join with no ON, or a recursion with nothing to end it."
        name = re.search(r'referenced column "([^"]+)"', err, re.I)
        if name and re.search(r'(=|<>|!=|\bin\s*\(|\blike\s|,)\s*"?' + re.escape(name.group(1)) + r'"?\s*(\)|,|$|\s)', sql, re.I) \
                and not re.search(r"select\b[^;]*\b" + re.escape(name.group(1)) + r"\b[^;]*\bfrom\b", sql, re.I | re.S):
            return (f"Text goes in single quotes: '{name.group(1)}'. Without them (or in double quotes) the terminal takes it for a "
                    "column name. Inside the quotes, spell it exactly as the cabinet does, capitals included.")
        if "syntax error" in e and re.search(r"\d,\d{3}\b", sql):
            return "Numbers are written without commas: 200000000, not 200,000,000. The terminal reads a comma as the start of the next item."
        if "does not have a column named" in e:
            return "The cabinet (or its nickname) is right, but it has no column by that name. DESCRIBE <table> lists the columns; check the spelling."
        if "referenced table" in e and "not found" in e:
            return "That nickname or cabinet is not in this query's FROM. Give the cabinet a nickname after its name (FROM ventures p) and use the same one everywhere."
        if "set operations can only apply" in e or "same number of result columns" in e:
            return "Both halves of a UNION (or EXCEPT, INTERSECT) must select the same number of columns, in the same order."
        if "parser error" in e and re.search(r"\bgroup\s+by\b.*\bwhere\b", sql, re.I | re.S) and not re.search(r"\(", sql.split("group")[0] if "group" in sql.lower() else ""):
            return "WHERE comes before GROUP BY. A test on the piles themselves (on a COUNT or SUM) goes in HAVING, after GROUP BY."
        if "parser error" in e and re.search(r"\bhaving\b.*\bgroup\s+by\b", sql, re.I | re.S):
            return "HAVING comes after GROUP BY, never before. The order is WHERE, GROUP BY, HAVING, ORDER BY."
        if "catalog error" in e and "function" in e:
            return "No function by that name. The short names are COUNT, SUM, AVG, MIN, MAX and ROUND; SHEET shows the rest."
        if "catalog error" in e and "table" in e:
            return "There is no cabinet by that name. TABLES lists the twenty-five that exist."
        if "binder error" in e and "not found in from clause" in e:
            return "That column is not in the cabinet you named. DESCRIBE <table> lists a cabinet's columns; names must match exactly."
        if "must appear in the group by clause" in e:
            return "Every column in SELECT must either be listed in GROUP BY or sit inside COUNT, SUM, AVG, MIN or MAX."
        if "where clause cannot contain aggregates" in e:
            return "WHERE runs before the piles are made, so it cannot test a COUNT or a SUM. That test belongs in HAVING, after GROUP BY."
        if "parser error" in e and "syntax error at end of input" in e:
            return "The query stops too early. Something is missing at the end: a column, a cabinet name, or a closing bracket."
        if "parser error" in e:
            return "The terminal could not read that. Check the commas between columns, the quotes around text, and the order: SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT."
        if "conversion error" in e and "bool" in e:
            return "AND and OR need a whole test on each side. Not: Type = 'A' OR 'B'. Instead: Type = 'A' OR Type = 'B', or Type IN ('A', 'B')."
        if "conversion error" in e:
            return "A value could not be turned into the type asked for. Text that is not a number or a date cannot be treated as one."
        if "ambiguous" in e:
            return "Two cabinets in this query have a column with that name. Say which one: nickname.column."
        if "no function matches" in e:
            return "A function or operator was handed a type it cannot work with. Usually it is text where a date or a number is needed: CAST(column AS DATE) or CAST(column AS INTEGER) first."
        if "cannot compare" in e:
            return "Those two things are different types. Text needs single quotes; numbers and true/false do not; text that holds a date or number needs a CAST first."
        return "Read the message above once slowly; it usually names the word it tripped on. HELP lists commands; SHEET lists the SQL patterns."

    def answer_file(self):
        c = self.case
        path = play.saves.answers_dir() / f"{c['id']}.sql"
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def cmd_edit(self, _=None):
        if self.tut is not None or self.train is not None:
            return self.say(" Type it at the terminal for now. EDIT is for real cases.\n", A)
        if not self.case:
            return self.say(" Nothing on your desk to answer.\n", A)
        path = self.answer_file()
        if not path.exists():
            path.write_text(self.last_sql or f"-- Case {self.case['id']}: {self.case['title']}\n", encoding="utf-8")
        opened = False
        editors = ["notepad.exe"] if os.name == "nt" else [e for e in (os.environ.get("EDITOR"), "nano", "vim", "vi") if e]
        for editor in editors:
            try:
                if os.name == "nt":
                    subprocess.Popen([editor, str(path)])
                else:
                    subprocess.call([*editor.split(), str(path)])
                opened = True
                break
            except OSError:
                continue
        if not opened:
            return self.wrap(f"No editor could be opened. Edit {play.saves.shown(path)} with whatever you have, then type RUN; or simply type the query here.\n", A)
        self.say(f" Opened {play.saves.shown(path)}. Save it, then type RUN.\n", D)

    def cmd_run(self, _=None):
        if self.train is not None:
            return self.say(" RUN is for answer files upstairs. Down here, type the query.\n", A)
        if not self.case:
            return self.say(" Nothing on your desk to answer.\n", A)
        path = self.answer_file()
        if not path.exists() or not read_sql_file(path).strip():
            return self.say(f" {play.saves.shown(path)} is empty. Type EDIT to write in it.\n", A)
        if self.show(read_sql_file(path)):
            self.from_file = True

    def cmd_submit(self, _=None):
        if self.tut is not None:
            return self.tut_submit()
        if self.train is not None:
            return self.train_submit()
        c = self.case
        if c is None:
            return self.say(" Nothing on your desk to answer.\n", A)
        if not self.last_sql or self.last_case != c["id"]:
            return self.wrap("You have not run a query for this case yet. Run one first; SUBMIT hands in the last result on screen.\n", A)
        path = self.answer_file()
        tmp = Path(tempfile.gettempdir()) / f"casebook_submit_{c['id']}.sql"
        tmp.write_text(self.last_sql.strip() + "\n", encoding="utf-8")
        self.say("\n You put the printout in the pneumatic tube. It rattles away upstairs", G)
        for _ in range(3):
            sys.stdout.write(G + " ." + X)
            sys.stdout.flush()
            if not self.fast:
                time.sleep(0.5)
        self.say("\n")
        try:
            res = play.submit(self.state, self.cases, c, tmp)
        except duckdb.Error as e:
            return self.say(" The tube spits it back: it did not run.\n " + str(e) + "\n", R)
        if res["verdict"] != "CORRECT":
            self.beep("wrong")
            self.say(" " + self.pick("TUBE_WRONG", "THUNK. The tube returns your printout with a red stamp:"), R)
            stamp, _, note = res["verdict"].partition(". ")     # a shadow verdict carries a sentence after the stamp
            self.say(f"\n     ┌{'─' * (len(stamp) + 4)}┐\n     │  {stamp}  │\n     └{'─' * (len(stamp) + 4)}┘\n", R, 0.05)
            if note:
                self.wrap(note, R, "     ")
                self.say()
            if self.state["cases"].get(c["id"], {}).get("attempts", 0) >= 3:
                self.say(" Trying again costs nothing. HINT buys a pointer; TALK is free.\n", D)
            else:
                self.say(" Trying again costs nothing. HINT if you are stuck.\n", D)
            return self.shift_tick()
        if not self.from_file:
            path.write_text(self.last_sql.strip() + ";\n", encoding="utf-8")
        self.beep("right")
        self.say(" " + self.pick("TUBE_RIGHT", "DING. A green slip comes back:"), B)
        self.say(f"\n     ╔═══════════════════════════════════╗\n     ║   CASE {c['id']}  ·  C O R R E C T      ║\n     ╚═══════════════════════════════════╝\n", B, 0.06)
        self.say(f"   {res['xp']} XP   ({', '.join(res['notes'])})", A)
        for badge, why in res["earned"]:
            self.say(f"\n   ★ BADGE: {badge.upper()} ★", A, 0.1)
            self.wrap(why, A, "     ")
        self.say("\n A NOTE FROM A COLLEAGUE", B)
        self.wrap(c["debrief"])
        self.say()
        self.last_sql = None
        if res["promoted"] is not None:
            self.pause()
            self.promote(res["promoted"])
        self.shift_tick()
        self.next_folder(res["promoted"] is not None)

    def next_folder(self, promoted=False):
        nxt = self.case
        if nxt and nxt["level"] < self.lvl:
            self.wrap(f"With the floor quiet, someone wheels in a trolley of files nobody got to. Case {nxt['id']}, \"{nxt['title']}\", is on top. Type CASE.\n", A)
        elif nxt and nxt["boss"] and not promoted:
            self.wrap(f"The tube coughs once more and drops a RED folder on your desk. Priority. Case {nxt['id']}: \"{nxt['title']}\". Type CASE. Closing it takes you up a floor. The other folders on this floor stay on the board (CASES) if you want more practice first.\n", A)
        elif nxt:
            self.wrap(f"A new folder lands in your in-tray: case {nxt['id']}, \"{nxt['title']}\". Type CASE.\n", A)
        else:
            self.wrap(play.finale(self.state, self.cases) + "\n", A)

    def promote(self, lvl):
        floor, room, desc = FLOORS[min(lvl, 4)]
        self.beep("promote")
        self.say("\n Your badge warms in your pocket. At the north end, the lift doors open.", B)
        for step in ["  │ ▲ │", "  │ ▲ │", "  │ ▲ │"]:
            self.say(step, D, 0.25)
        ride = self.pick("LIFT", "")
        if ride:
            self.say()
            for line in ride.strip("\n").split("\n"):
                self.say(" " + line.strip(), D, 0.15)
        self.say(f"\n ═══ PROMOTED: {play.RANKS[min(lvl, 5)].upper()} ═══", A, 0.2)
        self.art()
        self.say(f"\n {floor}: {room}", B)
        self.wrap(desc + "\n")

    def cmd_hint(self, _=None):
        if self.tut is not None:
            step = self.step()
            return self.wrap("\"" + (step.get("nudge") or step.get("do") or step.get("ask")) + "\"\n", A)
        if self.train is not None:
            d = self.drill()[1]
            self.shaky()                     # free, and it costs no star, but the drill will be back sooner
            play.save(self.state, self.cases)
            return self.wrap("Hint: " + (d.get("tip") or "Read the blackboard once more (LESSON), then go with your first instinct.") + "\n", A)
        c = self.case
        if c is None:
            return self.say(" Nothing to hint at.\n", A)
        r = play.rec(self.state, c["id"])
        if r["hints"] < 3:
            cost = play.HINT_COST[r["hints"]]
            if TTY and input(f"{A} Hint {r['hints'] + 1} of 3 costs {cost} XP off this case. Buy it? (y/n) {X}").strip().lower() not in ("y", "yes"):
                return self.say(" You keep your XP.\n", D)
            r["hints"] += 1
            play.save(self.state, self.cases)
        self.say("\n You ring the colleague at the next desk.", G)
        for i in range(r["hints"]):
            self.wrap(f"Hint {i + 1}: {c['hints'][i]}", A)
        self.say()

    def cmd_giveup(self, _=None):
        if self.tut is not None:
            return self.say(" \"On day one?\" Type SKIP to pass a step.\n", A)
        if self.train is not None:
            return self.cmd_answer()
        c = self.case
        if c is None:
            return self.say(" Nothing to give up on.\n", A)
        if not TTY or input(f"{R} Give up on case {c['id']}? 0 XP and your streak resets. Type YES: {X}").strip().lower() != "yes":
            return self.say(" Good. Back to it.\n", D)
        before = self.lvl
        play.rec(self.state, c["id"]).update(status="revealed", date=play.today().isoformat())
        self.state["log"].append(c["id"])
        play.save(self.state, self.cases)
        self.say("\n Someone slides the worked answer across your desk:\n", G)
        self.say((ROOT / ".gm" / f"{c['id']}.sql").read_text(encoding="utf-8"), A)
        self.wrap(c["debrief"] + "\n")
        if self.lvl > before:
            self.promote(self.lvl)
        self.last_sql = None
        self.shift_tick()
        self.next_folder(self.lvl > before)

    def cmd_sync(self, arg=None):
        """SYNC, or SYNC TO <address>. The address is read from the line as typed: case matters in it."""
        m = re.match(r"\s*\w+\s+(?:--to|to)\s+(\S+)\s*;?\s*$", self.typed or "", re.I)
        if arg and not m:
            return self.say(" SYNC on its own, or SYNC TO <the address of your private repository>.\n", A)
        self.say(" You put the day's work in the out-tray ...", D)
        try:
            lines = play.sync(self.state, self.cases, m.group(1).rstrip(";") if m else None)
        except play.saves.SyncError as e:
            return self.wrap(str(e) + "\n", R)
        except OSError as e:
            return self.wrap(f"The out-tray jams ({type(e).__name__}). Your save is intact on this computer.\n", R)
        self.state.setdefault("drills", [])
        self.state.setdefault("settings", {})
        self.migrate()
        if self.state["cases"] or self.state["log"] or self.tut is None:
            self.tut = None
            self.state["tutorial"] = "done"
        play.save(self.state, self.cases)
        for line in lines:
            self.say(" " + line, A) if line.startswith("    ") else self.wrap(line, D)
        self.say()

    def cmd_fast(self, _=None):
        self.fast = not self.fast
        self.say(f" Typewriter {'off' if self.fast else 'on'}.\n", D)

    def cmd_cls(self, _=None):
        if TTY:      # piped output has no screen to clear, and off Windows "clear" complains without one
            os.system("cls" if os.name == "nt" else "clear")

    def cmd_about(self, _=None):
        self.wrap(ABOUT, G)

    def cmd_help(self, _=None):
        if self.train is not None:
            return self.say(TRAIN_HELP + "\n TABLES, DESCRIBE <table>, STATUS, FAST, CLS and QUIT work here too.\n", G, 0.005)
        self.say(HELP, G, 0.005)

    # ---------- the loop ----------

    def read_sql(self, first):
        lines = [first]
        if not re.sub(r"--.*$", "", first).rstrip().endswith(";") and not getattr(self, "told_more", False):
            self.told_more = True
            self.wrap("(No semicolon yet, so the terminal waits for more. End with ;  or press ENTER on an empty line to run.)", D)
        while not re.sub(r"--.*$", "", lines[-1]).rstrip().endswith(";"):
            try:
                nxt = self.ask(f"{D}.. {X}")
            except EOFError:
                break
            if not nxt.strip():
                break
            words = nxt.strip().rstrip(";").lower().split()
            if words and words[0] in self.commands and words[0] not in ("desc", "open", "say", "i", "l", "x", "?", "*") and len(words) <= 2:
                self.say(f" (No semicolon, so the terminal was still waiting. Taking the query as finished, then {words[0].upper()}.)", D)
                self.pending = nxt
                break
            lines.append(nxt)
        return "\n".join(lines)

    def run(self):
        self.boot()
        self.commands = {
            "help": self.cmd_help, "?": self.cmd_help, "look": self.cmd_look, "l": self.cmd_look,
            "case": self.cmd_case, "read": self.cmd_case, "inbox": self.cmd_case,
            "cases": self.cmd_cases, "board": self.cmd_cases, "map": self.cmd_map,
            "atlas": self.cmd_atlas, "world": self.cmd_atlas,
            "examine": self.cmd_examine, "x": self.cmd_examine, "inspect": self.cmd_examine, "search": self.cmd_examine,
            "talk": self.cmd_talk, "ask": self.cmd_talk, "speak": self.cmd_talk, "say": self.cmd_talk,
            "peek": self.cmd_peek, "sample": self.cmd_peek, "sound": self.cmd_sound, "theme": self.cmd_theme,
            "review": self.cmd_review, "warmup": self.cmd_review,
            "shift": self.cmd_shift, "today": self.cmd_shift, "card": self.cmd_shift,
            "puzzle": self.cmd_puzzle, "shuffle": self.cmd_puzzle, "jigsaw": self.cmd_puzzle,
            "star": self.cmd_star, "*": self.cmd_star, "asterisk": self.cmd_star, "companion": self.cmd_star,
            "what": self.cmd_what, "whats": self.cmd_what, "define": self.cmd_what, "glossary": self.cmd_what,
            "quiz": self.cmd_quiz,
            "status": self.cmd_status, "score": self.cmd_status, "badges": self.cmd_status,
            "about": self.cmd_about, "credits": self.cmd_about,
            "autographs": self.cmd_autographs, "autograph": self.cmd_autographs, "book": self.cmd_autographs,
            "inventory": self.cmd_inventory, "i": self.cmd_inventory, "inv": self.cmd_inventory,
            "tables": self.cmd_tables, "cabinets": self.cmd_tables,
            "describe": self.cmd_describe, "desc": self.cmd_describe, "open": self.cmd_describe,
            "edit": self.cmd_edit, "run": self.cmd_run, "submit": self.cmd_submit, "check": self.cmd_submit,
            "hint": self.cmd_hint, "solution": self.cmd_giveup, "sync": self.cmd_sync, "save": self.cmd_sync,
            "fast": self.cmd_fast, "cls": self.cmd_cls, "clear": self.cmd_cls,
            "tutorial": self.cmd_tutorial, "orientation": self.cmd_tutorial,
            "train": self.cmd_train, "training": self.cmd_train, "basement": self.cmd_train, "down": self.cmd_train,
            "lessons": self.cmd_lessons, "lesson": self.cmd_lesson, "blackboard": self.cmd_lesson,
            "sheet": self.cmd_sheet, "cheatsheet": self.cmd_sheet, "patterns": self.cmd_sheet,
            "answer": self.cmd_answer, "next": self.cmd_next, "skip": self.cmd_next,
            "leave": self.cmd_up, "upstairs": self.cmd_up, "stairs": self.cmd_up,
        }
        while True:
            try:
                line = self.ask(self.prompt()).strip()
            except KeyboardInterrupt:
                self.say(" ^C  (type QUIT to leave)\n", D)
                continue
            except EOFError:
                line = "quit"
            if not line:
                continue
            try:
                self.refresh()
                quit_now = self.handle(line)
                self.seen = self.stamp()
                if quit_now:
                    return
                self.ambient()
            except KeyboardInterrupt:
                self.say("\n ^C  (type QUIT to leave)\n", D)
            except EOFError:
                self.say()
            except Exception as e:   # one bad line must not end the session or lose progress
                self.say(f"\n The terminal hiccups and recovers. ({type(e).__name__}: {str(e)[:120]})", R)
                self.say(" Nothing is lost. If it keeps happening, QUIT and start again.\n", D)
                try:
                    play.save(self.state, self.cases)
                except Exception:
                    pass

    def ambient(self):
        """Now and then, the building makes itself heard."""
        self.quiet += 1
        lines = self.place().get("ambient")
        if lines and random.random() < .4:
            lines = regulars.PASSING
        if not lines or not TTY or self.tut is not None or self.quiet < 4 or random.random() > 0.3:
            return
        self.quiet = 0
        self.wrap(random.choice(lines) + "\n", D)

    def handle(self, line):
        commands = self.commands
        if re.fullmatch(r"table|(show|list)( me)?( all)?( the)? (tables|cabinets)", line.strip().rstrip("; ").lower()):
            line = "tables"                  # asked in words, or as other databases spell it
        self.typed = line
        lift = ("The lift is already as high as it goes." if self.lvl >= 4 or not self.case else
                "The lift panel blinks: BADGE INSUFFICIENT. Close the priority folder on this floor first.")
        eggs = {
            "xyzzy": "Nothing happens. The cabinets are unimpressed.",
            "north": lift, "up": lift, "lift": lift,
            "south": "That way lies the car park, and the end of your career in data.",
            "coffee": "You drink the coffee. It tastes of 1986. Your query is still wrong, or still unwritten.",
        }
        low = line.lower().rstrip(";").strip()
        word, _, rest = low.partition(" ")
        if low in ("quit", "exit", "q", "bye"):
            play.save(self.state, self.cases)
            self.say()
            self.wrap(self.pick("QUIT_LINES", "You switch off the terminal. The green glow fades slowly."), G)
            self.say(" Progress saved on this computer, in save/. SYNC carries it further.\n", D)
            return True
        self.did = None
        if self.offer:                       # a warm-up was offered above this prompt; it is never a gate
            self.offer = False
            if low in ("yes", "y", "ok", "okay", "sure", "yes please"):
                self.cmd_review()
                return False
            if low in ("no", "n", "nope", "later", "not now", "no thanks"):
                self.offer_off = True
                self.say(" The board keeps. Chalk is patient. (WARMUP, whenever you like.)\n", D)
                return False
        if self.tut is not None and low in ("skip", "skip all", "skip tutorial"):
            self.tut_skip(low != "skip")
            return False
        if self.tut is not None and TUTORIAL[self.tut]["kind"] in ("ask", "choice"):
            plain = not (word in commands or word in SQL_STARTS or word in BLOCKED)
            if (plain or low.strip("().") in ("a", "b", "c")) and self.tut_answer(line):
                return False
        if self.puzzle and re.search(r"\d", low) and re.fullmatch(r"[\d\s,.;\-]|(?:[\d\s,.;\-]|and|then)+", low):
            self.puzzle_answer(low)
            return False
        if self.quiz:
            pick = {"1": "a", "2": "b", "3": "c"}.get(low.strip("().: "), low.strip("().: "))
            if pick in ("a", "b", "c"):
                self.quiz_answer(pick.upper())
                return False
            self.quiz = None
            if star is not None:
                self.star_say("Fled, then. I shall keep the score to myself.")
        if self.puzzle:
            if word == "hint":
                p = self.puzzle
                first = p["order"].index(0) + 1
                self.wrap(f"Every query opens with SELECT: piece {first} goes first. Then FROM, any JOIN, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT.\n", A)
                return False
            if word not in ("puzzle", "shuffle", "jigsaw"):
                self.puzzle = None
        kind = self.kind()
        said = re.match(r"(?:the answer is|answer is|it is|its|it's|answer:|answer|option)\s+(.+)", low)
        if kind in ("choice", "value") and said:
            line, low = said.group(1), said.group(1)
            word, _, rest = low.partition(" ")
        if kind == "choice" and not (word in commands and low.strip("().") not in ("a", "b", "c")) and self.train_answer(line):
            return False
        if kind == "blank":
            # a gap may be filled with a word that is also a command (DESC, FROM...); the gap wins then
            fill = self.drill()[1].get("fill", "").lower().split()
            is_fill = bool(fill) and word == fill[0] and not (word in ("desc", "describe") and rest)
            looks_sql = word in SQL_STARTS and bool(rest)
            core = {"hint", "answer", "next", "skip", "look", "l", "help", "?", "lesson", "lessons", "talk", "sheet", "map", "atlas",
                    "inventory", "i", "inv", "tables", "status", "cls", "fast", "sound", "puzzle", "review", "submit", "train",
                    "case", "cases", "sync", "tutorial", "leave", "stairs", "upstairs", "blackboard", "cheatsheet", "patterns",
                    "star", "*", "asterisk", "companion", "what", "glossary", "quiz", "shift", "today", "card", "warmup"}
            is_command = (word in commands and (bool(rest) or word in core)) or low in ("give up", "giveup") or word in ("up", "north")
            if is_fill or not (is_command or looks_sql):
                self.train_answer(line)
                return False
        if kind == "value" and not (word in commands or word in SQL_STARTS or word in BLOCKED or low.startswith(("(", "--"))
                                    or word in ("up", "north") or low in ("give up", "giveup")):
            self.train_answer(line)
            return False
        if kind == "value" and word == "code":
            self.train_answer(rest)
            return False
        if low in ("give up", "giveup"):
            self.cmd_giveup()
        elif self.train is not None and word in ("up", "north"):
            self.cmd_up()
        elif word in commands:
            if commands[word](rest) is not False:
                self.did = commands[word].__name__
        elif word in SQL_STARTS or word in BLOCKED or low.startswith(("(", "--")):
            if self.show(self.read_sql(line)):
                self.did = "sql"
            if getattr(self, "pending", None):
                later, self.pending = self.pending, None
                if self.tut is not None and self.did not in (None, "cmd_tutorial"):
                    self.tut_advance()
                self.did = None
                return self.handle(later)
        elif low in eggs or word in eggs:
            self.say(" " + eggs.get(low, eggs.get(word)) + "\n", D)
        elif world and word in getattr(world, "VERBS", {}):
            self.wrap(world.VERBS[word] + "\n", D)
        elif line.rstrip().endswith(";") or " from " in f" {low} ":
            import difflib
            near = difflib.get_close_matches(word, sorted(SQL_STARTS), 1, 0.6)
            self.say(" That looks like SQL, but the terminal does not know its first word.", R)
            self.wrap((f"Did you mean {near[0].upper()}? " if near else "") + "A query starts with SELECT (or WITH). Check the spelling and type it again.\n", A)
        else:
            self.say(f" You don't know how to \"{line[:40]}\". Type HELP.\n", D)
        if self.tut is not None and self.did not in (None, "cmd_tutorial"):
            self.tut_advance()
        return False


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if os.name == "nt":
        os.system("")  # switches on colour codes in the Windows console
    build_db.ensure()                # a fresh copy has no database yet: build it from records/, carry on
    check.health(say=print)          # which cases and drills stand on the records that arrived (cached per build)
    Game().run()


if __name__ == "__main__":
    main()
