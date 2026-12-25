# Case 037: As far as we know

*Level 2 · Senior Analyst · 100 XP*

Wednesday, 14:00. Someone from the results desk puts a stack of yearly forms in front of
you: "Cups of tea, umbrellas, apologies: every venture writes down how far it has got, once a year. I need one honest total
for each thing we count. The forms are not all filled in, before you ask."

## The question

For each measure, how many ventures have reported a figure so far, what do their latest
figures add up to, and how does that compare with what those same ventures are aiming for?

## Why it matters

Each form gives the total reached so far, not what was added that year. The figure to use
is the last one a venture actually wrote down, and it has to be compared with the targets of
the same ventures.

## What to hand back

The figure reached on a yearly form is a running total: it already includes the years
before. For each venture and measure, use the form of the latest year that has a figure.
A blank form says nothing about that year; a 0 is a figure. A venture with no figure at all
for a measure is left out of that measure altogether, its target included.

One row per measure, five columns:

1. the measure
2. the number of ventures with at least one figure for it
3. the total reached, adding up each venture's latest figure
4. the total target of those same ventures
5. column 3 as a percentage of column 4, to one decimal place

Measures in alphabetical order.

Write your query in `save/answers/037.sql`, then run `uv run play.py check`.
