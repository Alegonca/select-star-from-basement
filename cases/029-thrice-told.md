# Case 029: Thrice told

*Level 4 · Architect · 100 XP*

Wednesday, 14:15, the Drawing Office. A red circle on the old blueprint: "Region is written
down three times. Once on each country, once as a list on each venture, once as a
single name on each starter loan. I want to keep it on the country only and work the
rest out. What would I lose?"

## The question

If the region of a venture or of a starter loan were derived from the regions
of its countries, in how many cases would that reproduce what is stored today, in how many
would the stored version turn out to be only part of the picture, and in how many can the
two not be reconciled at all?

## Why it matters

A column that can always be derived is a column that can go out of step. But dropping it
is only safe if the derivation gives back exactly what people see now, and the exceptions
are the rows somebody will ask about.

## What to hand back

For a venture, the stored regions are the names in `venture_regions`; for a
starter loan, the stored region is `loans.Region` (one name, or nothing). The
country regions of a row are the distinct values of `countries.Region` over the countries
listed on it. A listed country that is not in `countries` still counts as a country in
column 2, and has no region to offer.

One row per table and country-count class that occurs, six columns:

1. the table: `ventures` or `loans`
2. how many countries the row lists: `none`, `one` or `several`
3. the number of rows (ventures or loans) in that class
4. how many are `exact`: at least one stored region, at least one country, and the stored
   regions are precisely the country regions, no more and no fewer
5. how many are `partial`: every stored region is one of the country regions, but at
   least one country region is not stored
6. how many are neither: everything else, including rows with no stored region or no
   country region

Columns 4, 5 and 6 add up to column 3. Show 0 where there is nothing to count. Row order
does not matter.

Write your query in `save/answers/029.sql`, then run `uv run play.py check`.
