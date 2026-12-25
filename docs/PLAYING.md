# Playing SELECT * FROM BASEMENT: the reference

The [manual](manual.pdf) is enough to start. This page holds the rest: every command,
the Training Room, the floors, the scoring, the plain command line, and notes for Linux
and the Steam Deck.

![The boot screen: title, first-morning text, status bar and the start of orientation](screen-boot.svg)

## Orientation

A first run starts with the Registrar's orientation: fifteen short steps in five parts (the
room, the cabinets, the terminal, the tube, the building). It is not a list of things to
copy. You answer questions from what is on the screen, predict what the terminal will
refuse, mend a query that runs but finds nobody, and end by answering a practice request
with no card. `SKIP` passes a step, `SKIP ALL` ends orientation, and `TUTORIAL` brings it
back at any time.

## The Training Room

`TRAIN` takes you down to the basement: 30 short lessons and 232 drills. Lessons 1 to 17 go
from the first `SELECT` to joins, subqueries and `WITH`. Lessons 18 to 27 cover what the
upper floors need: `UNION`, window functions, running totals, calendars without holes,
dates, text splitting, latest-per-group, runs, recursive queries and checking one
column against another. Lessons 28 and 29 are about connecting many cabinets at once, and lesson 30 about adding up things that are not
the same thing.

Each lesson is a small errand for someone in the building, and it mixes four kinds of drill:

- **What do you think?** Read a query and predict what comes back: answer A, B or C.
- **Fill the gap.** One piece of a query is missing; type only that piece and watch it run.
- **Fix it / your turn.** Repair a broken query someone left on the blackboard, or write
  one from a precise request. A wrong answer tells you what went wrong, often exactly
  which beginner's mistake it was.
- **The lock.** Each lesson ends with a lock: find a number or a word by querying however
  you like, type it, and take what is inside. `INVENTORY` shows your collection.

The Chalk Keeper runs each new pattern on the records before you try it. Hints are free,
`ANSWER` shows a working query, and nothing counts against you. Drills in a row without a
slip build a roll, each finished lesson is scored with one to three stars, and `PUZZLE`
hands you a query in pieces to put back in clause order.

Old drills come back. `REVIEW` (or `WARMUP`) offers up to five that are due: what you
slipped on returns the next day, then after 3, 7, 16 and 35 days. `SHIFT` prints today's
card: a suggested quarter of an hour. `UP` takes you back to your desk.

**Star** (ASTERISK, built-in assistant, version 1.986) lives in the terminal. `STAR` helps
with the drill in front of you in three steps: which parts the query needs, then its shape
with the names blanked out, then the Chalk Keeper's note. `WHAT HAVING` explains a SQL
word, `QUIZ` asks five quick questions on the words so far, and `STAR OFF` mutes the
remarks. On cases upstairs Star only explains words and points at lessons.

![The Training Room: its commands, lesson 1 on the blackboard and the first drill](screen-training.svg)

## Commands

Commands are not case sensitive. `HELP` lists them inside the game.

| Command | What it does | Also accepted |
|---|---|---|
| `LOOK` | look around the room | `L` |
| `EXAMINE <thing>` | look closely at something in the room, or something you carry | `X`, `INSPECT`, `LOOK AT` |
| `TALK` | have a word with whoever runs the floor | `ASK`, `SPEAK` |
| `TALK TO <name>` | have a word with one of the regulars, who are not on the staff. `LOOK` says who is about | |
| `AUTOGRAPHS` | the regulars who have signed your book, out of twelve | `BOOK` |
| `MAP` | the building, and where you are | |
| `INVENTORY` | what you carry, and your badges | `I`, `INV` |
| `CASE` | read the request on your desk; `CASE 4` pulls case 004 from the board | `READ`, `INBOX` |
| `CASES` | the case board: open, solved, locked | `BOARD` |
| `STATUS` | rank, XP, streak, badges | `SCORE`, `BADGES` |
| `TABLES` | list the tables (the game calls them cabinets) | `CABINETS` |
| `DESCRIBE <table>` | one table's columns and types | `DESC`, `OPEN` |
| `PEEK <table>` | a few records of a table; `PEEK <table> <column>` shows which values a column holds and how often | `SAMPLE` |
| `SELECT ...` | any SQL; it runs when a line ends with `;` | `WITH`, `FROM`, `SHOW`, `SUMMARIZE`, `EXPLAIN`, `PRAGMA`, `VALUES`, `TABLE`, or an opening `(` |
| `EDIT` | open `save/answers/NNN.sql` for this case in an editor | |
| `RUN` | run that answer file | |
| `SUBMIT` | hand in the last query you ran | `CHECK` |
| `HINT` | buy the next hint: 15, 30, then 50 XP (free in the Training Room) | |
| `GIVE UP` | see the solution: 0 XP, streak broken | `SOLUTION` |
| `TRAIN` | go down to the Training Room | `TRAINING`, `BASEMENT`, `DOWN` |
| `LESSONS` | the lessons and how far you have got | |
| `REVIEW` | a warm-up: up to five old drills that are due | `WARMUP` |
| `SHIFT` | today's card: a warm-up, a lesson, a case | `TODAY`, `CARD` |
| `PUZZLE` | a query in pieces: type the numbers in the right order | `SHUFFLE`, `JIGSAW` |
| `STAR` | the assistant: step-by-step help on the current drill; `STAR OFF` mutes its remarks | `*`, `COMPANION` |
| `WHAT <word>` | what a SQL word means; `WHAT` alone lists the words | `DEFINE`, `EXPLAIN`, `GLOSSARY` |
| `QUIZ` | five quick questions on the words so far | |
| `SHEET` | every SQL pattern from the lessons on one page | `CHEATSHEET`, `PATTERNS` |
| `SYNC` | commit your save; with a repository of your own, send and fetch it. `SYNC TO <address>` connects one | `SAVE` |
| `FAST` | switch the typewriter effect on or off | |
| `SOUND` | switch the beeps on or off (tunes on Windows, the terminal bell elsewhere) | |
| `THEME <name>` | screen colour: `green`, `amber`, `white` or `blue` | |
| `CLS` | clear the screen | `CLEAR` |
| `TUTORIAL` | replay the orientation | `ORIENTATION` |
| `ABOUT` | what is invented here, and what is not | |
| `HELP` | the command list | `?` |
| `QUIT` | save and leave | `EXIT`, `Q`, `BYE` |

In the Training Room, `SUBMIT`, `HINT`, `TABLES`, `DESCRIBE` and SQL work as upstairs, plus:

| Command | What it does | Also accepted |
|---|---|---|
| `LESSON` | the blackboard again: explanation, pattern, drill | `BLACKBOARD` |
| `LESSON 4` | jump to lesson 4 | |
| `A`, `B`, `C` | answer a "what do you think?" question | |
| a word or number | fill a gap, or try an answer on a lock | `CODE <answer>` |
| `ANSWER` | show a query that works, to type in yourself | |
| `NEXT` | pass over this drill for now | `SKIP` |
| `UP` | back upstairs to your desk | `LEAVE`, `UPSTAIRS`, `STAIRS` |

Good to know:

- Long query: press ENTER and keep typing. Nothing runs until the semicolon.
- The up and down arrows recall earlier lines, also from earlier sessions. TAB completes
  table names, column names and SQL words.
- When a query fails, the game adds a plain sentence about the likely cause.
- The terminal is read-only. `INSERT`, `UPDATE`, `DROP` and the like are refused.
- A query that runs for more than 30 seconds is stopped.
- `EDIT` opens Notepad on Windows and `$EDITOR` (then nano, vim, vi) elsewhere.
- A correct answer typed at the terminal is saved to `save/answers/NNN.sql` for you.
- `HINT` and `GIVE UP` ask you to confirm first.
- The checker ignores column names. Column order matters, numbers match within 0.01, and
  row order only matters when the case asks for one.
- An answer that is right only because today's records happen to hide its flaw gets a red
  stamp saying so.

## Floors and ranks

Each floor is a level. The Training Room sits below them and has no rank. Every prepared
level ends in a boss case; closing it opens the lift.

| Level | Floor | Rank | SQL territory | Prepared cases |
|---|---|---|---|---|
| 0 | Ground floor: the Registry | Desk Officer | Warm-up: filtering, grouping, basic joins | 14: three desk requests, then 11, one of them the boss |
| 1 | First floor: the Analysts' Pool | Analyst | Joins and aggregation with traps | 13, one of them the boss |
| 2 | Second floor: the Clock Room | Senior Analyst | Window functions, CTEs, date logic | 9, one of them the boss |
| 3 | Third floor: the Archive | Data Detective | Recursive queries, pivots, gaps and islands, deduplication | 10, one of them the boss |
| 4 | Rooftop: the Drawing Office | Architect | Understanding and redesigning the raw tables: keys, dependencies, redundancy, types | 6, one of them the boss |
| 5 | Rooftop | Principal | Open briefs: you propose the question, Claude plays the sceptical reviewer | live, with Claude |

That is 52 prepared cases. The three desk requests (032 to 034) come first: they need only
lessons 1 to 3, and they do not count towards unlocking the boss. `CASES` in the game, or
`uv run play.py list`, shows the board. A boss unlocks after two solves in a row without
hints, so you can move up before finishing a floor; `CASE 4` pulls any open case from the
board onto your desk.

The records are invented, and `uv run make_records.py` writes them again. Change its seed
and you get a building of your own; a case that those records do not support is withheld,
and it does not block the boss or the lift.

## Scoring

| Event | XP |
|---|---|
| Solve a case | 100 |
| Solve a boss case | 200 |
| Correct on the first submission | +25 |
| Hints 1, 2, 3 | -15, -30, -50 (they add up: all three cost 95) |
| Third hint-free solve in a row, and each one after | +10 |
| Wrong answer | 0, try again as often as you like |
| Training Room drill, the first time you get it right | +10 |
| Give up | 0 for that case, and the streak resets |

- **Streak:** consecutive solves without hints.
- **Boss cases:** the boss of a level unlocks after two hint-free solves in a row on that
  level, or once the level's other cases are done.
- **Promotion:** closing the boss moves you up a floor. Giving up on it also moves you up,
  for 0 XP.
- **Badges:** named for the trap you survived, and awarded once each. Finishing orientation
  without skipping a step earns Orientation Day, three first-submission solves in a row
  earn First Try, and doing every drill in the Training Room earns Basement Graduate.

`play.py` holds the rules. Progress is stored in `save/progress.json`, with a readable copy
in `save/PROGRESS.md`. Neither is meant to be edited by hand.

## The plain command line

The same game without the adventure, sharing the same score. Write each answer in
`save/answers/NNN.sql`.

```sh
uv run play.py                # scoreboard and your open case
uv run play.py case [N]       # read a case (default: the open one)
uv run play.py check [N]      # check save/answers/NNN.sql
uv run play.py hint [N]       # buy the next hint
uv run play.py solution [N]   # give up and see the solution (0 XP)
uv run play.py list           # all cases and where you stand
uv run play.py sync           # commit your save; with a repository of your own, send and fetch it
uv run play.py sync --to URL  # connect your save to a private repository of your own
```

On Windows, `play.cmd` with arguments does the same: `play.cmd check`. Elsewhere,
`./play.sh check`.

Explore the data and try queries (read-only):

```sh
uv run sql.py                                     # list the tables
uv run sql.py loans                              # one table's columns
uv run sql.py "select * from loans limit 5"      # run a query
uv run sql.py save/answers/001.sql                # run your answer file
```

## Saves, and playing on two computers

Your score, your answers and your terminal history live in `save/`, inside the game
folder. The game's repository ignores that folder, so updating the game with `git pull`
never touches it. `QUIT` saves on the computer you are at.

To play on two computers, give the save a private repository of your own. Create an empty
private repository wherever you keep your code, then, once on each computer:

```sh
uv run play.py sync --to <the address of your repository>
```

`SYNC TO <address>` inside the game does the same. From then on, `SYNC` at the end of a
session and before starting on the other computer keeps the two in step: it commits the
save, merges what the other computer sent, and pushes. Without a repository of your own,
`SYNC` only commits the save locally. Nothing is ever sent to this repository, and the
game plays the same if you never sync.

## With Claude as game master (optional)

The game needs no AI. If you use Claude Code, open the folder in it: `CLAUDE.md` makes
Claude a game master, not a solver. It can review a query you have solved ("review 003"),
play the sceptical reviewer for open briefs on level 5, and write new cases in the format
above.

## Linux and the Steam Deck

The game runs on Linux and macOS as it is; `play.sh` is the launcher. Off Windows, sound
is the terminal bell only.

On a Steam Deck (tested on Ubuntu under WSL, not yet on a Deck itself):

1. In Desktop Mode, open Konsole and install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. Clone the repository into your home folder.
3. Run `./play.sh` once, with a connection: uv fetches what the game needs, and the
   database is built on first start.
4. To launch from Gaming Mode: add Konsole to Steam as a non-Steam game, and set its launch
   options to `--fullscreen -e /home/deck/select-star-from-basement/play.sh`. Raise Konsole's font size
   to taste.

The on-screen keyboard (Steam + X) is fine for drills and commands; for writing whole
queries a Bluetooth keyboard is kinder. To carry your save between the Deck and another
computer, see "Saves" above; pushing to your own private repository needs an SSH
key or a token on the Deck.

## The files

```
select-star-from-basement/
├── play.cmd, play.sh    launchers for the adventure
├── adventure.py         the game: the text adventure (a front end only)
├── lessons*.py          the Training Room: lessons, drills, quests
├── world.py             the building: rooms, things to examine, residents, noises
├── regulars.py          the visitors: who they are and what they say; portraits.py draws them
├── companion.py         Star, the built-in assistant
├── play.py              the rules, the score and the plain command-line game
├── saves.py             where the save lives and how it travels
├── sql.py               run a query or describe a table
├── check.py             compares a result with the expected one; the data check
├── drift.py             keeps lesson text true on records nobody has seen
├── make_records.py      invents the records and writes them to records/
├── build_db.py          builds casebook.duckdb from records/
├── records/             the invented records; world.csv is the list of countries
├── simulate.py          plays thousands of games by code; probes every drill with mistakes
├── cases/               one request per file: NNN-slug.md
├── docs/                this page, the images, the captures and the script that draws them
├── SCHEMA.md            the tables, one line each
├── CONTRIBUTING.md      how to add a case
├── CLAUDE.md            rules for Claude as game master
└── .gm/                 the answers: do not open
```

Made on your computer and ignored by the repository: `casebook.duckdb` (built from `records/`) and `save/` (your score, answers and history).
