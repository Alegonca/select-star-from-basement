# Case 043: Receipts enclosed

*Level 1 · Analyst · 100 XP*

Wednesday, 9:50. The Masked Accountant empties an envelope of receipts onto your desk. Most of them smell of
hairspray, and all of them are now flat. "Taxis, sandwiches, one cassette for the journey. Some belong to a visit and some
belong to nothing I can find. Tell me what each floor has claimed, and how much visiting it did for it."

## The question

For each floor, how many people have worked there, how many visits did they make, how much
have they claimed in all, and how much of that was claimed without naming a visit?

## Why it matters

People, visits and receipts are three lists that meet only in a name. Put side by side they
make a tidy sheet. Put together carelessly they make a very generous one.

## What to hand back

One row per floor, five columns:

1. the floor
2. the number of people on its staff list, including those who have since left
3. the number of visits those people made
4. the total they claimed, in voltines
5. the part of that total on claims that name no visit at all, in voltines

The head of the building belongs to no floor and is left out. Largest total claimed first.

Write your query in `save/answers/043.sql`, then run `uv run play.py check`.
