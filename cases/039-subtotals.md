# Case 039: Subtotals

*Level 3 · Data Detective · 100 XP*

Friday, 9:20. Lance Moustache has been investigating the yearbook and has found a page with too much white space: "Regions,
and the subregions inside each one, and a line per region that brings it together. The
countries add up nicely. The ventures do not, and I would like to know they are right."

## The question

For each subregion, and for each region as a whole, how many countries are there and how many
different ventures include at least one of them?

## Why it matters

A reader adds up the lines of a table to check it. Where the lines do not add up, it has to
be because of the world and not because of the query.

## What to hand back

One row per subregion in the list of countries, and one more row per region for the region as
a whole. Four columns:

1. the region
2. the subregion, or `All` on the row for the whole region
3. the number of countries
4. the number of different ventures that include at least one of those countries. A venture
   in several subregions of a region counts once on each of their rows, and once on the
   region's `All` row.

Regions A to Z. Within a region the `All` row comes first, then the subregions A to Z.

Write your query in `save/answers/039.sql`, then run `uv run play.py check`.
