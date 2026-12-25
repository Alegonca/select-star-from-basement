# Case 016: Four corners

*Level 3 · Data Detective · 100 XP*

It's Thursday, 16:40. The regional desks meet tomorrow, and the starter loans coordinator wants
one slide instead of four: "Put every desk side by side. Same columns, one line each,
so nobody argues about whose numbers are whose."

## The question

For each of the four regional desks, how many starter loans are there, and how do they
split by where they stand today?

## Why it matters

A long list of region and status pairs is hard to read across. A status is a stage in a
file, not a verdict on anyone; one line per desk lets the desks compare like with like,
but only if every loan lands on exactly one line.

## What to hand back

One row per desk. There are four: the Neon Strand, the Static Sea, the
Chrome Belt and the Vector Alps.
Every starter loan is filed with one of them, and its region code says which, whether or
not its region name is filled in. Between them the four rows must account for every starter loan: none left over,
none on a line of its own. Six columns:

1. the desk's region, as the records write it (`Chrome Belt`, without the article)
2. the number of loans
3. how many are finished: status `Repaid`
4. how many are `Paying Out`
5. how many are `Cancelled`
6. how many are at any other stage (approved, or at a legal stage, or whatever else a
   status may say)

Show 0 where a desk has no loans in a column. Desk with the most loans first.

Write your query in `save/answers/016.sql`, then run `uv run play.py check`.
