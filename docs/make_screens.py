"""Turn captured game output into the SVG images of play used in README.md and docs/PLAYING.md.

    uv run docs/make_screens.py

Reads docs/captures/NAME.txt (raw output of adventure.py, colour codes intact) and
docs/captures/NAME.in (the commands that were piped in), and writes docs/*.svg.

To refresh a capture, run the game in a scratch copy of the repo, never in the repo
itself (the game writes its save to save/), starting without a save/ folder and with the
database already built and checked (uv run check.py --data), so that neither lands in the
capture:

    uv run adventure.py < docs/captures/boot.in > boot.txt 2>/dev/null
    COLUMNS=78 uv run adventure.py < docs/captures/desk.in > desk.txt 2>/dev/null

(boot is 100 columns wide; desk, query and train are 78.)

Then copy the .txt over the one in docs/captures/ and run this script.

Piped input is not echoed, so this script puts each command back after its prompt.
Never capture HINT, ANSWER, GIVE UP or a correct SUBMIT: the images must not give answers away.
The pictures are about the game, not the records: a capture named in THIN has every result
table cut to its first rows, with a line saying how many were left out. The stored capture
is cut too, so the repository holds no more of the records than the pictures show.
docs/captures/orientation.in is not drawn; the CI workflow pipes it through the game.
"""
import base64
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

DOCS = Path(__file__).parent
sys.path.insert(0, str(DOCS.parent))
import world  # noqa: E402  (the rooms are drawn from the game's own sketches)

CAPTURES = DOCS / "captures"

# the game's five colours, as a green-phosphor screen would show them
COLOURS = {"2;32": "#1f9d49", "32": "#35d46b", "92": "#8dffa9", "93": "#ffb627", "91": "#ff6b5e"}
DEFAULT = "32"
FONT = "VT323, 'Cascadia Mono', Consolas, Menlo, monospace"
FACE = ("<style>@font-face{font-family:VT323;src:url(data:font/woff2;base64,"
        + base64.b64encode((DOCS / "vt323.woff2").read_bytes()).decode() + ")}</style>")
SIZE, CW, LH = 20, 8, 18            # a character cell on the old terminals: narrow and tall
PROMPT = "\x1b[92m> \x1b[0m"
CURSOR = "█"
THIN = {"train": 2}      # capture name -> rows kept of each result table
COLS = 78                   # the desk, query and train captures were made with COLUMNS=78
LEFT_OUT = "left out here"
NAME = "SELECT * FROM BASEMENT"


def thin(raw: str, keep: int) -> str:
    """Cut every result table to its first `keep` rows and say so inside the table."""
    out, body, rows, dropped = [], False, 0, 0
    for line in raw.split("\n"):
        bare = re.sub(r"\x1b\[[0-9;]*m", "", line)
        if bare.startswith("├"):
            body, rows, dropped = True, 0, 0
        elif body and bare.startswith("│"):
            if LEFT_OUT in bare:            # cut on an earlier run
                body = False
            else:
                rows += 1
                if rows > keep:
                    dropped += 1
                    continue
        elif body and bare.startswith("└"):
            if dropped:
                inner = len(bare) - 2
                note = f" ... {dropped} more, {LEFT_OUT}"
                out.append("│" + note[:inner].ljust(inner) + "│")
            body = False
        out.append(line)
    return "\n".join(out)


def read_capture(name: str) -> list[list[tuple[str, str]]]:
    """Return the session as lines of (colour, text) runs, with the typed commands put back."""
    path = CAPTURES / f"{name}.txt"
    raw = path.read_text(encoding="utf-8").replace("\r", "")
    if name in THIN:
        cut = thin(raw, THIN[name])
        if cut != raw:
            path.write_text(cut, encoding="utf-8", newline="\n")
        raw = cut
    typed = (CAPTURES / f"{name}.in").read_text(encoding="utf-8").splitlines()
    parts = raw.split(PROMPT)
    out = parts[0]
    for i, rest in enumerate(parts[1:]):
        cmd = typed[i] if i < len(typed) else ""
        out += f"\x1b[92m> {cmd}\x1b[0m\n" + rest
    lines, colour = [], DEFAULT
    for line in out.split("\n"):
        runs = []
        for piece in re.split(r"(\x1b\[[0-9;]*m)", line):
            if piece.startswith("\x1b["):
                code = piece[2:-1]
                colour = code if code in COLOURS else DEFAULT
            elif piece:
                runs.append((colour, piece))
        lines.append(runs)
    return lines


def plain(runs) -> str:
    return "".join(t for _, t in runs)


def crop(lines, start=None, end=None, back=0):
    """Keep from the first line containing `start` (minus `back` lines) up to the line
    containing `end`, which becomes a waiting prompt with a cursor."""
    a = 0
    if start:
        a = next(i for i, l in enumerate(lines) if start in plain(l)) - back
    b = len(lines)
    if end:
        b = next(i for i, l in enumerate(lines) if i > a and plain(l) == end)
        lines = lines[:b] + [[("92", "> " + CURSOR)]]
        b += 1
    lines = lines[a:b]
    while lines and not plain(lines[0]).strip():
        lines = lines[1:]
    while lines and not plain(lines[-1]).strip():
        lines = lines[:-1]
    return lines


# Box-drawing characters as the arms of a cross: left, right, up, down. 1 is a single line, 2 a double.
ARMS = {"─": "1100", "│": "0011", "┌": "0101", "┐": "1001", "└": "0110", "┘": "1010", "├": "0111", "┤": "1011",
        "┬": "1101", "┴": "1110", "┼": "1111", "═": "2200", "║": "0022", "╔": "0202", "╗": "2002", "╚": "0220",
        "╝": "2020", "╡": "2011"}
SHADES = {"▓": ("2 0", "2 2"), "▒": ("2 2", "2 2"), "░": ("1.4 2.6", "1.4 2.6")}      # dots: on and off, for odd and even rows
SHAPES = {"■": "M1 5h6v7h-6z", "□": "M1 5h6v7h-6zM2.2 6.2v4.6h3.6v-4.6z", "◆": "M4 4l3.6 5l-3.6 5l-3.6-5z",
          "►": "M.5 4.5l7 4.5l-7 4.5z"}


def box(ch, x, y) -> str:
    """One box-drawing character in its cell, as a path, so that lines meet in every viewer."""
    left, right, up, down = map(int, ARMS[ch])
    cx, cy, d = x + CW / 2, y + LH / 2, []
    for arm, edge in ((left, x), (right, x + CW)):
        away = 2 if arm and edge > cx else -2
        for off, side in ((-2, up), (2, down)) if arm == 2 else ((0, 0),) if arm else ():
            start = cx + ((away if side == 2 else -away) if arm == 2 and (up == 2 or down == 2) else 0)
            d.append(f"M{start:g} {cy + off:g}H{edge:g}")
    for arm, edge in ((up, y), (down, y + LH)):
        away = 2 if arm and edge > cy else -2
        for off, side in ((-2, left), (2, right)) if arm == 2 else ((0, 0),) if arm else ():
            start = cy + ((away if side == 2 else -away) if arm == 2 and (left == 2 or right == 2) else 0)
            d.append(f"M{cx + off:g} {start:g}V{edge:g}")
    return "".join(d)


def text_runs(runs, x0, top):
    """One line of the screen, its cells starting at (x0, top): letters as text pinned to their columns,
    everything a terminal draws (lines, blocks, shades) as shapes."""
    out, col = [], 0
    for colour, text in runs:
        ink, lines, shapes = COLOURS[colour], "", ""
        for m in re.finditer(r"([█▓▒░▀▄])\1*|[─│┌┐└┘├┤┬┴┼═║╔╗╚╝╡]|[■□◆►]|[^\s█▓▒░▀▄─│┌┐└┘├┤┬┴┼═║╔╗╚╝╡■□◆►]+", text):
            chunk, x = m.group(0), x0 + (col + m.start()) * CW
            if chunk[0] in SHADES:
                for y in range(0, LH, 2):
                    on, off = map(float, SHADES[chunk[0]][y // 2 % 2].split())
                    if chunk[0] == "▓" and y // 2 % 2 == 0:
                        shapes += f"M{x:g} {top + y:g}h{len(chunk) * CW}v2h-{len(chunk) * CW}z"
                        continue
                    across, high = 2.0 * (y // 2 % 2), min(on, 2)
                    while across + on <= len(chunk) * CW:
                        shapes += f"M{x + across:g} {top + y:g}h{on:g}v{high:g}h-{on:g}z"
                        across += on + off
            elif m.group(1):
                high = LH if chunk[0] == "█" else LH / 2
                y = top + (LH / 2 if chunk[0] == "▄" else 0)
                out.append(f'<path fill="{ink}" shape-rendering="crispEdges" '
                           f'd="M{x:g} {y:g}h{len(chunk) * CW + 0.2:g}v{high + 0.2:g}H{x:g}z"/>')
            elif chunk in ARMS:
                lines += box(chunk, x, top)
            elif chunk in SHAPES:
                out.append(f'<path fill="{ink}" fill-rule="evenodd" transform="translate({x:g} {top:g})" d="{SHAPES[chunk]}"/>')
            else:
                out.append(f'<text x="{x:g}" y="{top + 14:g}" fill="{ink}" textLength="{len(chunk) * CW}" '
                           f'lengthAdjust="spacingAndGlyphs">{escape(chunk.replace("✱", "*"))}</text>')
        if lines:
            out.append(f'<path fill="none" stroke="{ink}" stroke-width="1.4" d="{lines}"/>')
        if shapes:
            out.append(f'<path fill="{ink}" d="{shapes}"/>')
        col += len(text)
    return out


def picture(body: list[str], width: float, height: float, title: str) -> str:
    """A dark screen with a thin edge."""
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}" height="{height:g}" '
        f'viewBox="0 0 {width:g} {height:g}" font-family="{FONT}" font-size="{SIZE}" role="img">',
        f"<title>{escape(title)}</title>", FACE,
        '<defs><radialGradient id="glow" cx="50%" cy="45%" r="80%"><stop offset="0" stop-color="#0b2013"/>'
        '<stop offset="1" stop-color="#040805"/></radialGradient></defs>',
        f'<rect x="1" y="1" width="{width - 2:g}" height="{height - 2:g}" rx="5" fill="url(#glow)" '
        'stroke="#1f9d49" stroke-width="2"/>',
        *(b for b in body if b), "</svg>", ""])


def screen(lines, title, cols=100, pad=20) -> str:
    """A stretch of play under a bar in reverse video, the way the programs of the time wore their names."""
    width, bar = cols * CW + 2 * pad, 26
    left, _, right = title.partition(": ")
    body = [f'<path fill="#35d46b" d="M2 2H{width - 2:g}V{bar}H2z"/>',
            f'<text x="{pad}" y="20" fill="#04140a">{escape(left)}</text>',
            f'<text x="{width - pad:g}" y="20" fill="#04140a" text-anchor="end">{escape(right.upper())}</text>']
    for i, runs in enumerate(lines):
        body += text_runs(runs, pad, bar + 14 + i * LH)
    return picture(body, width, bar + 14 + len(lines) * LH + 16, title)


FLOORS = (  # sketch in world.py, sign by the lift, room, what it teaches
    (4, "R", "THE DRAWING OFFICE", "keys, redundancy, types:", "how else to build it"),
    (3, "3", "THE ARCHIVE", "recursion, pivots,", "gaps, duplicates"),
    (2, "2", "THE CLOCK ROOM", "window functions, WITH,", "dates"),
    (1, "1", "THE ANALYSTS' POOL", "joins and totals that", "count things twice"),
    (0, "0", "THE REGISTRY", "your desk: filtering,", "grouping, first joins"),
    ("basement", "B", "THE TRAINING ROOM", "30 lessons, 232 drills,", "from the first SELECT"),
)


def building() -> str:
    """The building in section, made of the game's own room sketches, with the lift at the north end."""
    width, high, dim, amber = 800, 176, COLOURS["2;32"], COLOURS["93"]
    shaft, body = width - 84, []
    for n, (key, sign, name, *about) in enumerate(FLOORS):
        y, art = 14 + n * high, world.PLACES[key]["art"].split("\n")
        below = key == "basement"
        body.append(f'<path fill="{"#0d3019" if below else "none"}" stroke="{dim}" stroke-width="2" '
                    f'd="M14 {y}H{width - 14}V{y + high}H14zM{shaft} {y}V{y + high}"/>')
        left = 26 + (54 - max(map(len, art))) // 2 * CW
        for i, line in enumerate(art):
            body += text_runs([("92" if below else "32", line)], left, y + (high - len(art) * LH) / 2 + i * LH)
        body.append(f'<text x="484" y="{y + 66}" fill="{amber}" font-size="30">{escape(name)}</text>')
        for i, words in enumerate(about):
            body.append(f'<text x="484" y="{y + 94 + i * 22}" fill="{COLOURS["92"]}" font-size="22">{escape(words)}</text>')
        if key != 0:
            body.append(f'<text x="{shaft + 35}" y="{y + 104}" fill="{dim}" font-size="50" text-anchor="middle">{sign}</text>')
    ground = 14 + 5 * high
    body.append(f'<path fill="{dim}" d="M2 {ground - 3}H{width - 2}v6H2z"/>')
    body.append(f'<path fill="#07130b" stroke="{amber}" stroke-width="2.5" d="M{shaft + 10} {ground - 112}h50v108h-50z'
                f'M{shaft + 35} {ground - 112}v108M{shaft + 35} {ground - 112}V{ground - 160}"/>')
    return picture(body, width, 28 + 6 * high, f"{NAME}: the building")


def main() -> None:
    boot = read_capture("boot")
    desk, query, train = read_capture("desk"), read_capture("query"), read_capture("train")
    drill = [i for i, l in enumerate(train) if "WHAT DO YOU THINK? Read" in plain(l)][0]
    shots = {
        "screen-boot.svg": screen(crop(boot, end="> quit"), f"{NAME}: first morning"),
        "screen-training.svg": screen(crop(train, start="> train", end="> star", back=1),
                                      f"{NAME}: the Training Room", COLS),
        "screen-desk.svg": screen(crop(desk, start="> look", end="> x mug", back=1),
                                  f"{NAME}: your desk", COLS),
        "screen-query.svg": screen(crop(query, start="> select ShortName, Contry", end="> submit", back=1),
                                   f"{NAME}: a slip, a query, and Star", COLS),
        "screen-drill.svg": screen(crop(train[drill:], end="> quit"),
                                   f"{NAME}: a drill downstairs", COLS),
        "screen-stamp.svg": screen(crop(query, start="> submit", end="> quit", back=1),
                                   f"{NAME}: the red stamp", COLS),
    }
    shots["art/building.svg"] = building()
    for name, svg in shots.items():
        (DOCS / name).write_text(svg, encoding="utf-8", newline="\n")
        print(f"docs/{name}  {len(svg):,} bytes")


if __name__ == "__main__":
    main()
