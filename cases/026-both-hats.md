# Case 026: Both hats

*Level 1 · Analyst · 100 XP*

Thursday, 16:00. The Stereo twins are drafting a note, one word each, on how the
two sets of records overlap: "Some firms hand out starter loans and also run
ventures. How much of the starter loans portfolio sits with those that wear both hats?"

## The question

Split the starter loans in two: those whose delivery partner is also the registered
firm of at least one venture, and all the others. For each group, how many
loans are there, how many different delivery partners, and how much money was approved?

## Why it matters

The note argues from the starter loans totals. The two groups together have to add up to the
starter loans portfolio everyone knows, to the voltine.

## What to hand back

Two rows, four columns:

1. the group, written exactly `Both` (the delivery partner has at least one venture) or `Starter loans only`
2. the number of starter loans, whatever their status
3. the number of different delivery partners
4. total starter money approved, in voltines

Two records are the same firm when they carry the same identifier, however the
name is spelled. A loan with no delivery partner recorded belongs to `Starter loans only`
and adds nothing to column 3. Any order.

Write your query in `save/answers/026.sql`, then run `uv run play.py check`.
