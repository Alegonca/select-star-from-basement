"""Where the player's save lives, and how it travels between computers.

    save/progress.json      the score (written by play.py)
    save/PROGRESS.md        its readable copy
    save/answers/NNN.sql    the player's queries
    save/.history           what was typed at the terminal (stays on this computer)

The game's own repository ignores save/. The folder becomes a small git repository of its
own the first time the player asks for SYNC, and it is sent only to a repository the player
names: `uv run play.py sync --to <url>`. Nothing here creates a remote repository, and the
game runs the same with no save repository and with no git at all.

Every git command for the save goes through git() below. It refuses to run unless
save/.git exists and it sets a ceiling, so a command can never fall through to the game's
repository one folder up.
"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
SAVE = ROOT / "save"          # the simulator and the tests point this somewhere else
BRANCH = "main"
KEPT = "Your save is intact on this computer."
IGNORE = ".history\n*.tmp\n*.damaged*\n*.draft*.sql\nfrom-old-layout*/\n"


def state_path() -> Path:
    return SAVE / "progress.json"


def answers_dir() -> Path:
    return SAVE / "answers"


def history_path() -> Path:
    SAVE.mkdir(parents=True, exist_ok=True)
    return SAVE / ".history"


def shown(path: Path) -> str:
    """A path as the player should read it: relative to the game folder when it is inside it."""
    try:
        return Path(path).relative_to(SAVE.parent).as_posix()
    except ValueError:
        return str(path)


def free_name(path: Path) -> Path:
    """`path`, or the first numbered sibling that does not exist yet. Nothing is ever overwritten."""
    n, out = 1, path
    while out.exists():
        n += 1
        out = path.with_name(f"{path.name}.{n}")
    return out


# ---------- the move from the old layout ----------

def migrate():
    """Saves used to sit in the game folder itself (progress.json, PROGRESS.md, answers/, .history).

    Move them into save/ once. Returns a line to show the player, or None when there was nothing
    to do. A file is only ever moved to a name that is free: if save/ already holds a different
    score, or a different file of the same name, the old one is set aside in save/from-old-layout/
    instead. progress.json moves last, so a move that was interrupted starts again on the next run.
    """
    root = SAVE.parent
    if root != ROOT:                       # redirected: never reach for files of the real game
        return None
    old_state, old_answers = root / "progress.json", root / "answers"
    try:
        old_sql = [f for f in old_answers.iterdir() if f.is_file() and f.name != ".gitkeep"] if old_answers.is_dir() else []
    except OSError:
        old_sql = []
    if not old_state.is_file() and not old_sql:
        return None
    aside = []                             # made only if something has to be set aside

    def move(src: Path, rel: str, dest: Path) -> None:
        target = dest / rel
        if target.exists():
            if target.is_file() and target.read_bytes() == src.read_bytes():
                return src.unlink()        # the same file is already there
            if not aside:
                aside.append(free_name(SAVE / "from-old-layout"))
            target = aside[0] / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(target))

    try:
        both = state_path().is_file() and old_state.is_file()
        if both and state_path().read_bytes() != old_state.read_bytes():
            aside.append(free_name(SAVE / "from-old-layout"))
        dest = aside[0] if aside else SAVE
        for f in old_sql:
            move(f, f"answers/{f.name}", dest)
        for name in ("PROGRESS.md", ".history", "progress.json"):
            if (root / name).is_file():
                move(root / name, name, dest)
        try:                               # the old answers folder, if nothing of the player's is left in it
            keep = old_answers / ".gitkeep"
            if keep.is_file() and keep.stat().st_size == 0:
                keep.unlink()
            old_answers.rmdir()
        except OSError:
            pass
        if dest != SAVE:
            return f"An older save was found beside the game. Yours in save/ was kept; the older one was set aside in {shown(dest)}/."
        line = "Your save has moved to save/ (score, answers, history). Nothing else changed."
        if aside:
            line += f" Older files that differed from ones already in save/ were set aside in {shown(aside[0])}/."
        return line
    except OSError as e:
        return f"The old save could not be moved to save/ ({type(e).__name__}). It was left where it is."


def _game_git(args, data=None):
    """Read from the game's own repository (never write). None if there is no git, no repository, or no answer."""
    exe = shutil.which("git")
    if not exe or not (ROOT / ".git").exists():
        return None
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
    env.update(GIT_CEILING_DIRECTORIES=str(ROOT.parent), GIT_TERMINAL_PROMPT="0")
    try:
        r = subprocess.run([exe, *args], cwd=ROOT, env=env, capture_output=True, timeout=20,
                           **({"input": data} if data is not None else {"stdin": subprocess.DEVNULL}))
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def recover():
    """The game's repository used to track the save, so the update that stopped tracking it can delete it.

    If there is no save at all, look through the commits this folder has had checked out (its
    reflog, so a fresh clone finds nothing and nobody inherits somebody else's score) for the
    last progress.json, and put it and its answers back, in save/. Returns a line for the player.
    """
    if SAVE.parent != ROOT or state_path().exists() or (ROOT / "progress.json").exists():
        return None
    revs = _game_git(["rev-list", "-g", "-n", "400", "HEAD"])
    seen = list(dict.fromkeys(revs.decode("ascii", "replace").split())) if revs else []
    if not seen:
        return None
    found = _game_git(["cat-file", "--batch-check"], "".join(f"{c}:progress.json\n" for c in seen).encode())
    rev = next((c for c, line in zip(seen, (found or b"").decode("utf-8", "replace").splitlines()) if " blob " in line), None)
    raw = _game_git(["show", f"{rev}:progress.json"]) if rev else None
    try:
        state = json.loads(raw.decode("utf-8-sig")) if raw else None
    except (ValueError, UnicodeError):
        return None
    if not isinstance(state, dict) or not (any(state.get(k) for k in ("cases", "log", "drills", "badges")) or state.get("tutorial") is not None):
        return None                        # nothing was ever played there
    try:
        names = _game_git(["ls-tree", "-r", "-z", "--name-only", rev, "--", "answers/", "PROGRESS.md"]) or b""
        for name in [n for n in names.decode("utf-8", "replace").split("\0") if n and not n.endswith(".gitkeep")]:
            blob, target = _game_git(["show", f"{rev}:{name}"]), SAVE / name
            if blob is not None and ".." not in name.split("/") and not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(blob)
        SAVE.mkdir(parents=True, exist_ok=True)
        state_path().write_bytes(raw)
    except OSError as e:
        return f"Your earlier save is in the game's history but could not be put back ({type(e).__name__})."
    return "An update took your save out of the game's repository. It was found in the history and put back, in save/."


# ---------- git, for the save folder only ----------

class SyncError(Exception):
    """A sync that could not be done. The text is written for the player; the save is untouched."""


def has_repo() -> bool:
    return (SAVE / ".git").exists()


def _run(args, timeout=120):
    exe = shutil.which("git")
    if not exe:
        raise SyncError("Git is not installed on this computer, so the save stays here, in save/. Nothing is lost; SYNC needs git.")
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
    env.update(GIT_CEILING_DIRECTORIES=str(SAVE.parent), GIT_TERMINAL_PROMPT="0")
    try:
        return subprocess.run([exe, *args], cwd=SAVE, env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise SyncError("Git did not answer in time. " + KEPT + " Try SYNC again later.")
    except OSError as e:
        raise SyncError(f"Git could not be started ({type(e).__name__}). " + KEPT)


def _text(b: bytes) -> str:
    return b.decode("utf-8", "replace").strip()


def _clean(s: str) -> str:
    """One short line of what git said, without any password that was part of an address."""
    lines = [x.strip() for x in s.splitlines() if x.strip()]
    pick = next((x for x in lines if x.lower().startswith(("fatal:", "error:", "remote:"))), lines[-1] if lines else "no message")
    return re.sub(r"//[^/@\s]+@", "//", pick)[:160]


def git(*args, check=True, timeout=120):
    """Run git in the save folder. Returns the finished process (stdout and stderr are bytes)."""
    if not has_repo():
        raise SyncError("The save folder is not a repository yet. SYNC makes it one.")
    r = _run(args, timeout)
    if check and r.returncode:
        raise SyncError(explain(_text(r.stderr)))
    return r


def out(*args) -> str:
    r = git(*args, check=False)
    return _text(r.stdout) if r.returncode == 0 else ""


def explain(err: str) -> str:
    low, url = err.lower(), re.sub(r"//[^/@\s]+@", "//", remote_url() or "that address")
    if any(w in low for w in ("authentication failed", "permission denied", "could not read username", "could not read password",
                              "terminal prompts disabled", "403", "access denied", "publickey")):
        return ("The far end refused your credentials. Sign in to git for that repository, then SYNC again. " + KEPT)
    if any(w in low for w in ("could not resolve", "unable to access", "failed to connect", "timed out", "connection", "network is")):
        return "The line is down: the save's repository could not be reached. " + KEPT + " Try SYNC again later."
    if any(w in low for w in ("does not appear to be a git repository", "repository not found", "not found", "no such")):
        return (f"There is no repository at {url}. Check the address, or name another: "
                "uv run play.py sync --to <url>. " + KEPT)
    return f"Git gave up ({_clean(err)}). " + KEPT


def ensure_repo() -> None:
    """Make save/ a git repository of its own if it is not one yet. Local settings only."""
    SAVE.mkdir(parents=True, exist_ok=True)
    if not has_repo():
        r = _run(["init", "-q"])
        if r.returncode or not has_repo():
            raise SyncError(f"The save folder could not be made a repository ({_clean(_text(r.stderr))}). " + KEPT)
        git("symbolic-ref", "HEAD", f"refs/heads/{BRANCH}")
    for name, text in ((".gitignore", IGNORE), (".gitattributes", "* -text\n")):
        if not (SAVE / name).exists():       # bytes travel as they are: no line-ending conversion
            (SAVE / name).write_text(text, encoding="utf-8", newline="\n")
    if out("config", "--local", "--get", "core.autocrlf") != "false":
        git("config", "--local", "core.autocrlf", "false")
    # commits are signed with whatever git is set up with; only if nothing is, a neutral local name
    for key, value in (("user.name", "player"), ("user.email", "player@localhost")):
        if not out("config", "--get", key):
            git("config", "--local", key, value)


def remote_url():
    return (out("config", "--get", "remote.origin.url") or None) if has_repo() else None


def _norm(url: str) -> str:
    u = re.sub(r"^[a-z+]+://", "", url.strip().lower())
    u = re.sub(r"^[^/@]+@", "", u).replace(":", "/").replace("\\", "/")
    return re.sub(r"(\.git)?/*$", "", u)


def game_origin():
    """The address the game itself was cloned from, if any. Read only; saves never go there."""
    got = _game_git(["config", "--get", "remote.origin.url"])
    return _text(got) if got else None


def connect(url: str):
    """Point the save at a repository of the player's own. Returns the address it had before."""
    url = (url or "").strip().strip("\"'")
    if not url or url.startswith("-") or any(c.isspace() for c in url):
        raise SyncError("That is not an address. It looks like: uv run play.py sync --to <url of your private repository>")
    theirs = game_origin()
    if theirs and _norm(theirs) == _norm(url):
        raise SyncError("That is the game's own repository. A save goes to a private repository of your own.")
    before = remote_url()
    if before is None:
        git("remote", "add", "origin", url)
    elif before != url:
        git("remote", "set-url", "origin", url)
    return before


def disconnect(before) -> None:
    if before is None:
        git("remote", "remove", "origin", check=False)
    else:
        git("remote", "set-url", "origin", before, check=False)


def commit(message: str) -> bool:
    git("add", "-A")
    if git("diff", "--cached", "--quiet", check=False).returncode == 0 and out("rev-parse", "--verify", "-q", "HEAD"):
        return False
    r = git("commit", "-q", "-m", message, check=False)
    if r.returncode:
        raise SyncError(f"The save could not be committed ({_clean(_text(r.stderr) or _text(r.stdout))}). " + KEPT)
    return True


def _blob(rev: str, path: str):
    r = git("show", f"{rev}:{path}", check=False)
    return r.stdout if r.returncode == 0 else None


def _tree(rev: str) -> list:
    r = git("ls-tree", "-r", "-z", "--name-only", rev, check=False)
    return [p for p in r.stdout.decode("utf-8", "replace").split("\0") if p] if r.returncode == 0 else []


def _remote_branch() -> str:
    names = [n.split("/", 1)[1] for n in out("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin").split()
             if "/" in n and not n.endswith("/HEAD")]
    for want in (BRANCH, "master"):
        if want in names:
            return want
    return sorted(names)[0] if names else BRANCH


def _draft(path: Path) -> Path:
    n, target = 1, path.with_suffix(".draft.sql")
    while target.exists():
        n += 1
        target = path.with_suffix(f".draft{n}.sql")
    return target


def _bring_in(tip: str, base, park: set) -> list:
    """File by file, what the other computer sent. progress.json is merged by the game itself.

    Missing here: take theirs. Changed there and untouched here since the last sync: take theirs.
    Changed on both sides: keep mine, unless the case was solved there and not here; then their
    answer is kept and mine is parked beside it as NNN.draft.sql.
    """
    parked = []
    for path in _tree(tip):
        parts = path.split("/")
        if path in ("progress.json", "PROGRESS.md") or ".." in parts or parts[0].lower() == ".git":
            continue
        local, theirs = SAVE / path, _blob(tip, path)
        if theirs is None:
            continue
        if not local.exists():
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_bytes(theirs)
            continue
        if not local.is_file() or local.read_bytes() == theirs:
            continue
        m = re.fullmatch(r"answers/(\d{3})\.sql", path)
        if m and m.group(1) in park:
            draft = _draft(local)
            local.replace(draft)
            local.write_bytes(theirs)
            parked.append((m.group(1), draft.name))
        elif base and _blob(base, path) == local.read_bytes():
            local.write_bytes(theirs)
    return parked


def sync(to, flush, merge, message) -> dict:
    """Commit the save; with a repository to send it to, also merge with it and push.

    flush()            write the state in memory to save/
    merge(remote)      merge the other computer's progress (a dict) into the state and write it;
                       returns the ids of cases solved there and not here
    message()          the commit message
    Returns {"mode": "local" | "first" | "synced", "url": ..., "parked": [(case, draft file)], "joined": bool}.
    Raises SyncError, with the files in save/ as they were or better.
    """
    flush()
    ensure_repo()
    for stuck in ("rebase", "merge"):                    # a half-finished one, by hand or from an old version
        git(stuck, "--abort", check=False)
    before = connect(to) if to else None
    try:
        commit(message())
        url = remote_url()
        if not url:
            return {"mode": "local", "url": None, "parked": [], "joined": False}
        parked, joined = [], False
        for attempt in range(4):
            git("fetch", "-q", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*")
            branch = _remote_branch()
            tip = out("rev-parse", "--verify", "-q", f"refs/remotes/origin/{branch}")
            if tip:
                raw = _blob(tip, "progress.json")
                try:
                    remote = json.loads(raw.decode("utf-8-sig")) if raw is not None else None
                except (ValueError, UnicodeError):
                    remote = None
                if not isinstance(remote, dict):
                    remote = None
                if to and raw is None and _tree(tip):
                    raise SyncError("That repository holds something else. A save goes to an empty private repository, "
                                    "or to one that already holds your save.")
                head = out("rev-parse", "--verify", "-q", "HEAD")
                base = out("merge-base", head, tip) if head else ""
                park = set(merge(remote) or ()) if remote is not None else set()
                parked += _bring_in(tip, base or None, park)
                if not head or base != tip:              # their history is not under mine: continue from theirs
                    git("update-ref", "HEAD", tip)
                    joined = joined or not base
                commit(message())
            r = git("push", "-q", "origin", f"HEAD:refs/heads/{branch}", check=False)
            if r.returncode == 0:
                return {"mode": "synced" if tip else "first", "url": url, "parked": parked, "joined": joined and bool(tip)}
            err = _text(r.stderr)
            if attempt == 3 or not any(w in err.lower() for w in ("rejected", "fetch first", "non-fast-forward")):
                raise SyncError(explain(err))
        raise SyncError("The other computer kept writing while this one tried. " + KEPT + " Try SYNC again.")
    except SyncError:
        if to and before != remote_url():
            disconnect(before)                           # a new address that did not hold is not kept
        raise
