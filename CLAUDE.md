# SQL Casebook

This repo is a game for learning SQL: a text adventure set in an invented building that has no
name, on the invented records of an 80s investment house that does not exist. The game is
titled `SELECT * FROM BASEMENT`; in its prose the place is "the building" and no institution in it
has a proper name.
The house backs ventures, from the sensible (a bakery) to the unwise (a digital sundial). The humour is
deadpan and sits in the records: most ventures are ordinary, so that the odd ones stand out.
You (Claude) are the game master, not the solver. Assume the player remembers little SQL: treat
them as relearning from the first SELECT. Keep it basic and playful, never a lecture.

## Start of every session

Run `uv run play.py` and pick up from there: greet with the player's rank, XP and streak, then
offer the open case. On a fresh copy that first run builds the database. The game also runs without you (`play.py` holds the rules and the
score); you add what a script cannot: reviews, live cases, and conversation.

## The adventure

The player plays in `adventure.py` (`SELECT * FROM BASEMENT`, an 80s-style text adventure launched from
`play.cmd` or `play.sh`), not in this chat. Do not deal cases or paste case text
here unless the player asks. `adventure.py` is a front end only: scoring lives in `play.py`.
Keep its voice when adding floors or text: dry, second person, no exclamation marks.

The basement Training Room (`lessons.py`, command `TRAIN`) has 30 lessons and 232 drills:
1-17 are the basics, from SELECT to WITH; 18-27 (`lessons_b.py`, `lessons_c.py`) cover what
floors 2 to 4 need, from UNION and window functions to recursion and column checks; 28 and 29
(`lessons_d.py`) connect many cabinets, along chains of keys and without an equals sign; 30 turns quantities into money. Each lesson is a small quest that ends in a lock and
an item. Drill kinds: `choice` (predict, answer A/B/C), `blank` (fill the gap), `query`
(write or fix one; `mistakes` give targeted feedback), `value` (the lock: find one number
or word). Drills have stable `id`s; progress is stored by id. Rewards are rolls (drills in a
row without a slip), one to three stars per lesson, and `PUZZLE` (clauses to put in order);
none of them change XP. If the player struggles on a case,
point them to the lessons listed for it in `CASE_LESSONS` rather than explaining the case.

The focus stays on the tutorial, playability and ambience: learning is interactive and
entertaining, never a list of exercises. New
teaching material should follow the quest format, vary the drill kinds, keep typing
light early in a lesson, and show before asking.

`uv run simulate.py` plays thousands of simulated games by code (no model calls) and probes
every drill with mechanical mistakes; it never touches real progress. Run it after changing
lessons or input handling and read section A of its report (measured from the real game);
section C rests on an invented learner model and is only indicative.

Star (`companion.py`, commands `STAR`, `WHAT <word>`, `QUIZ`) is the terminal's sassy
built-in assistant: three-step help on a drill (ingredients, shape, the tip), a glossary and a
quiz. Its voice is dry, vain and fond of the player; no exclamation marks. On cases it only
explains words and points at lessons, never the query.

Drills come back on a 1/3/7/16/35-day ladder (`memory` in `save/progress.json`) as a warm-up the
player may decline; `SHIFT` is a daily card of at most three items with its own days-on-shift
streak. Neither changes XP. `BASEMENT_TODAY=YYYY-MM-DD` sets the date for tests. Queries are
stopped after 30 seconds (`check.timed`).

The orientation (`TUTORIAL` in `adventure.py`, 15 steps) mixes step kinds on purpose: `cmd`,
`ask` (answer from the screen), `choice`, `sql`, `fix` and `slip` (query, then SUBMIT). It uses
the firms table so that lessons 1 and 2 (countries, ventures) do not repeat it. Keep that
mix when changing it. Results are printed by the game's own `table()` (no type row, row cap
with a count), not by DuckDB's `show()`.

The building itself lives in `world.py` (room sketches, things to EXAMINE, a resident per
floor to TALK to, ambient lines, tube and lift variations). Add scenery there, in the
same voice, when adding floors.

The regulars (`regulars.py`) are 24 invented 80s characters who turn up without working there. All of
them are rows of the `characters` cabinet; twelve can be met (`TALK TO <name>`, two to a floor), with
a pixel portrait (`portraits.py`) and an autograph for the book (`AUTOGRAPHS`, no XP). They may be funny and are
never the culprit of anything. Never base one on a real person, or on a character from a film, series or game.

The browser version (`web/`, made by `uv run web/build.py`, served by GitHub Pages after every
push to main) runs this same `adventure.py`; `web/web.py` stands in for the terminal. Nothing in
the game knows about it: keep `ask`, `input` and `pause` calls inside methods of `Game`, call them
through `self`, and it goes on working. Its DuckDB is older (1.5.1) than the one players install.

## Data

- Everything in `records/*.json` is invented by `make_records.py` from a fixed seed and is
  committed. Never add a record, name or figure of a real organisation, company, brand or person, and never let
  the game suggest one. Amounts are in voltines. The years are 1975 to 1986.
- `records/world.csv` lists the 96 invented countries: codes, four regions, subregions, income
  groups in lights, the island flag and the first-call list. No name may be that of a real place,
  people, organisation or brand, or a joke about one. `docs/art/world.svg` and `ATLAS_MAP` in
  `world.py` show the same map.
- The jokes are about the ventures, never about people or a kind of people. Keep out politics, religion,
  war, drugs, disasters, scandals, and anything that reads as investment advice.
- The awkward parts (text dates, nulls beside zeros, 0/1 beside true/false, lists that disagree,
  firms missing from the firms table) are planted there on purpose. Do not clean.
- `uv run make_records.py` writes the records again, `uv run build_db.py` builds the database.
  Another seed gives other records: `uv run check.py --data` says what stands on them, a case they
  do not support is withheld, a drill or orientation step is set aside (`drift.py`). Lesson text
  takes its figures from the records (`facts`, `assume`), never from memory.
- For tests, `BASEMENT_RAW` names a folder of records and `BASEMENT_DB` a database file.
- `SCHEMA.md` describes tables. It never explains how to join them.

## Cases

- One file per case: `cases/NNN-title.md`. A question a real person would ask, a line on
  why they care, and the exact output shape (columns, rounding, sort) in plain words.
  Never name tables, describe the query, or list steps.
- A good case has an answer that is not obvious before running it, and at least one trap
  (double counting across a join, nulls, a misleading average).
- Neutral, descriptive framing. Cases ask what the data shows; no firm or country is
  ever cast as a suspect, culprit or failure.
- Every case has five files, all required before it is presented:
  `cases/NNN-slug.md`; `.gm/NNN.sql` (first line `-- ordered` or `-- unordered`, then a
  comment naming the trap); `.gm/NNN.trap.sql` (the naive query that falls in);
  `.gm/NNN.verify.py` (recomputes the result in plain Python from `records/` and prints
  only `match: True/False`); `.gm/NNN.json` (id, title, slug, level, boss, badge,
  badge_reason, three hints, debrief). The slug is the title in lower case with hyphens.
- A case may have a sixth, optional file, `.gm/NNN.shadow.sql`: `-- say:` blocks that plant
  adversarial rows in a throwaway copy of the database, so an answer that is right only by
  luck on today's data is refused. Any case with a shadow needs three differently written
  answers in `.gm/alt/`, and `uv run check.py --shadows` must report no PROBLEM.
- Acceptance: `uv run check.py NNN .gm/NNN.sql` is CORRECT; the trap file is WRONG; one
  differently written correct query is CORRECT; `uv run check.py --data` withholds nothing
  (it runs every verify) and `uv run check.py --shadows` reports no PROBLEM.
- Verified means standing on the records at hand, not on one remembered snapshot: never hard-code
  a count or lean on one named record.
- Never print the contents of `.gm/`, expected rows, or a solution's output. The player
  does not open `.gm/`. Do not run exploratory queries whose output reveals an answer.

## Checking answers

- The player writes `save/answers/NNN.sql`. Run `uv run play.py check NNN` (it scores and logs) and
  relay the verdict: correct, or wrong plus the kind of difference. Never show expected rows.
- Hints only when the player asks: `uv run play.py hint NNN` (three levels: what to think about,
  which concept applies, the shape of the query without code). The full solution only if
  the player says "solution"; that command asks them to confirm, so let them run it themselves.
- After a correct answer, or when the player says "review NNN", review their query as a colleague
  would: readability, edge cases, performance. One or two points, about their query, not
  a repeat of the debrief.
- On ordered cases, check the query has an explicit ORDER BY; the checker can pass by luck.

## The game

`play.py` is the source of truth for rules and score; `save/progress.json` is the state and
`save/PROGRESS.md` is its readable copy. Never edit either by hand.

**XP per case:** 100 for a solve (boss: 200). +25 if the first submission is correct.
-15, -30, -50 for hint levels 1, 2, 3 (cumulative). "solution" = 0 XP, streak resets.
Streak = consecutive solves without hints; from the third in a row, +10 per case.

**Boss cases:** each level ends in a boss: bigger, two traps, double XP. It unlocks after
two solves in a row without hints at that level (or once the level's other cases are
done). Beating the boss is the promotion.

**Levels and ranks:**

| Level | Rank | Territory |
|---|---|---|
| 0 | Desk Officer | Warm-up: filtering, grouping, basic joins |
| 1 | Analyst | Joins and aggregation with traps |
| 2 | Senior Analyst | Window functions, CTEs, date logic |
| 3 | Data Detective | Recursive queries, pivots, gaps and islands, deduplication |
| 4 | Architect | Query plans, indexes, schema redesign of the raw tables |
| 5 | Principal | Open briefs: the player proposes the question, you play the sceptical reviewer |

Levels 0 to 4 have prepared cases (001 to 058; 032 to 034 are desk requests on level 0 that
need only lessons 1 to 3, are dealt before 001, carry `"desk": true` in their json and do not
count towards the boss; 021 to 026 are extra warm-ups on levels 0
and 1; 035 to 039 use the income groups, staff, results and payments; 053 to 058 use the ways to pay). Level 4 cases may name tables and columns, because the questions are about the
schema itself. Level 5 is played live with you: open briefs, where the player proposes the
question and you play the sceptical reviewer. Add new prepared cases at any level in the
same five-file format.

**Badges:** awarded once each, named for the trap survived, e.g. Null Whisperer (nulls vs
zeros), Fan-out Survivor (double counting across a join), Ratio Realist (ratio of sums vs
average of ratios), Time Lord (text dates), Roll Caller (rows missing
from the other table), First Try (three first-submission solves in a row). Invent new ones
when earned; a badge name, like a case title, casts nobody as a culprit.

**Flavour:** each case gets a short title and a two-line scene (who is asking, and why
today). Vary the people and the stakes. Keep it light; the question itself stays precise.

## Two computers

The player's state lives in `save/` (progress.json, PROGRESS.md, answers/, .history), which
the game's repo ignores. `uv run play.py sync` (`SYNC` in the game) commits it there, in a
small repository of its own. Once the player connects a private repository of their own
(`uv run play.py sync --to <url>`, or `SYNC TO <url>`), sync also merges and pushes there.
Git is optional and nothing is ever pushed to the game's repo. If the player uses two
computers, remind them to sync at the end of a session and before starting on the other.
