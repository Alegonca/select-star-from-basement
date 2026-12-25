# Case 015: Around the world

*Level 2 · Senior Analyst · BOSS · 200 XP*

Monday, 7:55, and the head of the floor is already in: "The retrospective is on Thursday.
I want one chart: the money growing and the map filling in, year by year. One table, and it has to add up when somebody checks it by hand."

## The question

For each year, how many ventures were approved and how much house money did they
carry, what does that add up to over time, how many countries appeared on a venture
for the first time that year, and how many countries had been reached in total by the end
of it?

## Why it matters

Two growth curves on one slide: money and map. Each can be double-counted in its
own way, and a retrospective is exactly where someone will add the numbers up by hand.

## What to hand back

A venture belongs to the year of the meeting that approved it. A country is reached
from the year of the first meeting that approved any venture listing it, whether
that venture covers one country or many. Money is never split between countries here:
the money columns are about ventures only.

One row per year in which ventures were approved, six columns:

1. the year, as a number
2. the number of ventures approved that year
3. the house money approved that year, in voltines
4. the cumulative house money approved up to and including that year, in voltines
5. the number of countries that appear on an approved venture for the first time that year
   (0 if none)
6. the cumulative number of countries reached up to and including that year

Latest year first.

Write your query in `save/answers/015.sql`, then run `uv run play.py check`.
