# Case 021: Everything else

*Level 0 · Desk Officer · 100 XP*

Monday, 14:20. A legal officer is tidying an annex before it goes out:
"Most starter loans hang off a standard contract. I need the ones that do not, year by year. Everything else, basically."

## The question

For each year of approval, how many starter loans were approved, how many of them are
not under a standard contract, and how much money was approved for those?

## Why it matters

The annex lists them one by one, so the count has to be complete. "Everything else" has to mean everything else.

## What to hand back

One row per approval year, four columns:

1. the year, as four-character text (for example `1979`), read from the approval date as
   published
2. the number of loans approved that year
3. the number of those that are not under a `Standard Contract`. A loan with no
   agreement type recorded is not under a standard contract, so it counts here.
4. total approved for the loans counted in column 3, in voltines

Latest year first.

Write your query in `save/answers/021.sql`, then run `uv run play.py check`.
