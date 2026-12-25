# Case 024: Since the new period

*Level 1 · Analyst · 100 XP*

Monday, 11:30. Roxanne Rollerink rolls past the islands desk, turns, and rolls past again, updating a table
before the annual boat trip: "One line per island country: ventures in all, and how many of those came
since the start of 1984. Every island country on the page, please, the boat has a seat for each."

## The question

For each island country, how many ventures include it, and how
many of those were approved on or after 1 January 1984?

## Why it matters

The table is read row by row by the people on the boat. A country that is not on the
page has nowhere to sit, and a zero is information too.

## What to hand back

One row per country flagged as an island in the list of countries, three columns:

1. the country's name
2. the number of ventures that include the country, whenever they were approved
3. the number of those approved at a meeting dated 1 January 1984 or later

Every island country gets a row, with 0 where there is nothing to count. Largest column 3 first;
equal values by largest column 2, then by country name in alphabetical order.

Write your query in `save/answers/024.sql`, then run `uv run play.py check`.
