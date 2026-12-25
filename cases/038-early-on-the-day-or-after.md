# Case 038: Early, on the day, or after

*Level 0 · Desk Officer · 100 XP*

Monday, 15:20. The cashier slides a ledger across the counter: "Instalments. Some go out
early, some on the day, some after, and some have not gone out yet. I would like four piles,
year by year, and I would like nothing left on the floor."

## The question

For each year, how many instalments were due, and how many of them were paid before the due
date, on it, after it, or not yet at all?

## Why it matters

The cashier plans the busy weeks from this table. An instalment that has not gone out yet
is waiting, which is not the same as having gone out after its date.

## What to hand back

An instalment belongs to the year of its due date.

One row per year, six columns:

1. the year, as a number
2. the number of instalments due that year
3. how many were paid before the due date
4. how many were paid on the due date
5. how many were paid after the due date
6. how many have no payment date on record

Columns 3 to 6 add up to column 2. Earliest year first.

Write your query in `save/answers/038.sql`, then run `uv run play.py check`.
