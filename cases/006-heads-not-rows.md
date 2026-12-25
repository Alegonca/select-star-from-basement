# Case 006: Heads, not rows

*Level 1 · Analyst · 100 XP*

Tuesday, just after lunch. Penny Slot is putting captions on some holiday slides, one for every
region: "For each region I need three numbers: how many countries are on the list
there, how many of them have a venture, and how many ventures there are."

## The question

For each region, how many countries are there, how many of those countries have at least
one venture, and how many ventures reach the region?

## Why it matters

The people who receive the postcard know their own region. A count
that is off by a handful is noticed faster than any figure in voltines.

## What to hand back

One row per region found in the list of countries, four columns:

1. the region
2. the number of countries in the region
3. the number of those countries with at least one venture
4. the number of ventures that include at least one country of the region. A
   venture counts once per region, however many of the region's countries it covers.

A region with no ventures still gets its row, with 0 in columns 3 and 4.
Most countries first.

Write your query in `save/answers/006.sql`, then run `uv run play.py check`.
