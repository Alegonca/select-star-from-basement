# Case 007: Side by side

*Level 1 · Analyst · 100 XP*

Wednesday, 16:40. Brenda Laser is setting up an evening with slides and a great deal of smoke, and wants one
table visible through it: "Ventures on the left, loans on the right, one line per
region. People will photograph that slide, so the money has to be the real money."

## The question

For each region, how many ventures reach it and how much house money do they
carry, and next to that, how many starter loans does the region have and how much
starter money was approved?

## Why it matters

The two sets of records are kept separately and share only the region. Putting two
independent sets of rows on the same line is exactly where a table starts to invent money.

## What to hand back

One row per region that has ventures, five columns:

1. the region
2. the number of ventures that reach the region
3. house money of those ventures, in voltines. A multi-region venture counts in full in
   every region it reaches.
4. the number of starter loans whose own recorded region name is this one, whatever their
   status
5. total starter money approved for those loans, in voltines

A starter loan whose recorded region name is missing, or is not the name of a region
that has ventures, is left out. Most house money first.

Write your query in `save/answers/007.sql`, then run `uv run play.py check`.
