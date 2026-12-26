"""The browser's side of the game: adventure.py runs as it is in the repository, with the few things that
belong to a terminal (reading a line, waiting, clearing the screen, sound, an editor, git) handed to the page.

The game stops and waits for the player in five places. A browser cannot stop, so its source is read once at
the start and those places, and whatever calls them, become async functions. Nothing on disk changes."""
import ast
import inspect
import json
import os
import re
import sys
import types
from pathlib import Path

import duckdb
import js

GAME = Path("/game")
SAVE = GAME / "save"
SWAPS = {   # what is true of a folder on a computer, said for a browser
    "SYNC              commit your save; send it to your own repository": "SYNC              copy your save, or load one from another computer",
    " Off Windows that means the terminal bell, on the big moments only.": "",
    "Progress saved on this computer, in save/. SYNC carries it further.": "Progress saved in this browser. SYNC gives you a copy to keep.",
}

CHIME = "boot"      # or "dream"
CUES = [            # (what the game prints, the sound that goes with it, whether it waits for the one before)
    ("CASEBOOK BIOS", "power", False),
    ("Loading SELECT * FROM BASEMENT", "floppy", True),
    ("You put the printout in the pneumatic tube", "tube", False),
    ("You roll the printout into the tube", "tube", False),
    ("C O R R E C T", "printer", True),
    ("★ BADGE:", "badge", True),
    ("You ring the colleague", "phone", False),
    ("The terminal beeps.", "error", False),
    ("The book closes by itself", "Kevin Fourthnote", True),
]
playing = None      # the game at the terminal: it knows whether SOUND is on


def sound(name, after=False):
    if playing is None or playing.sound:
        screen.send()
        js.toPage("sound", json.dumps([name, after]))


class Screen:
    encoding = "utf-8"

    def __init__(self):
        self.held = []

    def write(self, text):
        for said, name, after in CUES:
            if said in text:
                sound(name, after)
        self.held.append(text)
        return len(text)

    def flush(self):
        pass

    def send(self):
        if self.held:
            text = "".join(self.held)
            self.held.clear()
            for a, b in SWAPS.items():
                text = text.replace(a, b)
            js.toPage("out", text)

    def isatty(self):
        return True

    def reconfigure(self, **_):
        pass


screen = Screen()


def sleep(seconds):
    screen.send()
    js.toPage("wait", int(seconds * 1000))


def around(cls, name, before=None, after=None):
    """Have something happen before or after one of the game's own methods."""
    method = getattr(cls, name)

    def wrapped(self, *args, **more):
        if before:
            before(self, *args, **more)
        got = method(self, *args, **more)
        if after:
            after(self, got)
        return got

    wrapped.__name__ = name
    setattr(cls, name, wrapped)


def system(command):
    if command in ("clear", "cls"):
        screen.send()
        js.toPage("clear", "")
    return 0


_kept = {}


def keep():
    """Hand the page every file of the save that changed since the last time."""
    files = {}
    if SAVE.is_dir():
        for f in [SAVE / "progress.json", SAVE / "PROGRESS.md", *sorted((SAVE / "answers").glob("*.sql"))]:
            if f.is_file():
                files[f.relative_to(SAVE).as_posix()] = f.read_text(encoding="utf-8")
    if files and files != _kept:
        _kept.clear()
        _kept.update(files)
        js.toPage("save", json.dumps(files))


async def read_line(prompt="", kind="line"):
    keep()
    screen.send()
    got = await js.fromPage(prompt, kind)
    if got == "\x03":
        raise KeyboardInterrupt
    return got


async def settle(value):
    return await value if inspect.isawaitable(value) else value


class Wait(ast.NodeTransformer):
    """Turn the functions that wait for the player, and their callers, into async ones."""

    def __init__(self, names):
        self.names, self.inside = names, False

    def visit_FunctionDef(self, node):
        before, self.inside = self.inside, node.name in self.names
        self.generic_visit(node)
        if self.inside:
            node = ast.AsyncFunctionDef(**{f: getattr(node, f, None) for f in ast.AsyncFunctionDef._fields}, **where(node))
        self.inside = before
        return node

    def visit_Call(self, node):
        self.generic_visit(node)
        if not self.inside:
            return node
        f = node.func
        if isinstance(f, ast.Name) and f.id == "input":
            f.id = "_read_line"
            return ast.copy_location(ast.Await(node), node)
        if isinstance(f, ast.Subscript) and isinstance(f.value, ast.Name) and f.value.id == "commands":
            return ast.copy_location(ast.Await(ast.Call(ast.Name("_settle", ast.Load()), [node], [])), node)
        if called(node) in self.names:
            return ast.copy_location(ast.Await(node), node)
        return node


def where(node):
    return {k: getattr(node, k) for k in ("lineno", "col_offset", "end_lineno", "end_col_offset")}


def called(node):
    f = node.func
    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "self":
        return f.attr
    return None


def load_game():
    tree = ast.parse((GAME / "adventure.py").read_text(encoding="utf-8"))
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Game")
    calls = {}
    for fn in [n for n in cls.body if isinstance(n, ast.FunctionDef)]:
        inner = [n for n in ast.walk(fn) if isinstance(n, ast.Call)]
        calls[fn.name] = {called(n) for n in inner} | {"input" for n in inner if isinstance(n.func, ast.Name) and n.func.id == "input"}
    waits = {"input"}
    while True:
        more = {name for name, uses in calls.items() if uses & waits} - waits
        if not more:
            break
        waits |= more
    Wait(waits - {"input"}).visit(cls)
    ast.fix_missing_locations(tree)
    module = types.ModuleType("adventure")
    module.__file__ = str(GAME / "adventure.py")
    module._read_line, module._settle = read_line, settle
    sys.modules["adventure"] = module
    exec(compile(tree, module.__file__, "exec"), module.__dict__)
    return module


def beep(self, tune):
    if tune == "boot":
        sleep(0 if self.fast else 1.6)       # the floppy drive is still reading
    sound(CHIME if tune == "boot" else tune)


def query(self, sql, remember=True):
    """The disk chatters for a moment before the rows arrive; not when the typewriter is off."""
    if remember and not self.fast:
        sound("disk")
        sleep(.3)


async def edit(self, _=None):
    if self.tut is not None or self.train is not None:
        return self.say(" Type it at the terminal for now. EDIT is for real cases.\n")
    if not self.case:
        return self.say(" Nothing on your desk to answer.\n")
    path = self.answer_file()
    text = path.read_text(encoding="utf-8") if path.exists() else self.last_sql or f"-- Case {self.case['id']}: {self.case['title']}\n"
    got = await read_line(text, "edit")
    if got == "":
        return self.say(" You put the sheet back as it was.\n")
    path.write_text(got, encoding="utf-8")
    self.say(" Saved. Type RUN.\n")


async def sync(self, arg=None):
    import play
    play.save(self.state, self.cases)
    self.say(" The out-tray opens. Your save lives in this browser; the copy in the tray goes wherever you take it.\n")
    sound("modem")
    await read_line("", "sync")


def words(game, keywords):
    names = [r[0] for r in game.con.execute("show tables").fetchall()]
    cols = [r[0] for r in game.con.execute("select distinct column_name from information_schema.columns order by 1").fetchall()]
    js.toPage("words", json.dumps({"sql": names + cols + keywords}))


def prepare():
    os.chdir(GAME)
    os.system = system
    sys.stdout = screen
    import build_db
    import check
    lease = check.leash

    def leash(con):
        con = lease(con)
        try:
            con.execute("SET memory_limit='900MB'")
            # the browser's DuckDB is 1.5.1; this shortcut has a fault there (it stops case 037), mended by 1.5.6
            con.execute("SET disabled_optimizers='top_n_window_elimination'")
        except duckdb.Error:                     # the player's own connection is locked after its first lease
            pass
        return con

    check.leash = leash
    check.timed = lambda con, fn: fn()          # no second thread to hold the watch: the page does it
    build_db.main(say=lambda *_: None)
    # the check of the cases against these very records was run when the page was made
    found = json.loads((GAME / "health.json").read_text(encoding="utf-8"))
    check.health_file().write_text(json.dumps({**found, "key": check.health_key()}), encoding="utf-8")
    adventure = load_game()
    adventure.time = types.SimpleNamespace(sleep=sleep)
    adventure.Game.beep = beep
    adventure.Game.cmd_edit = edit
    adventure.Game.cmd_sync = sync
    around(adventure.Game, "show", query, lambda self, ran: ran and sound("result"))
    around(adventure.Game, "talk_regular", lambda self, name: sound(name))
    around(adventure.Game, "cmd_describe", lambda self, arg=None: sound("tray"))
    around(adventure.Game, "cmd_sound", after=lambda self, _: js.toPage("clicks", "on" if self.sound else "off"))
    around(adventure.Game, "next_folder", after=lambda self, _: self.case or sound("ending", True))
    edit.__name__, sync.__name__ = "cmd_edit", "cmd_sync"      # the game goes by these names
    keywords = re.search(r'keywords = \(([^)]*)\)', (GAME / "adventure.py").read_text(encoding="utf-8")).group(1)
    return adventure, " ".join(re.findall(r'"([^"]*)"', keywords)).split()


async def main():
    global playing
    adventure, keywords = prepare()
    js.toPage("ready", "")
    await js.fromPage("", "start")
    while True:
        game = playing = adventure.Game()
        js.toPage("clicks", "on" if game.sound else "off")
        words(game, keywords)
        await game.run()
        sound("off")
        game.con.close()
        await read_line(adventure.D + " [press ENTER to switch the terminal back on]" + adventure.X, "line")
