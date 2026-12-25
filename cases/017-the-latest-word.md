# Case 017: The latest word

*Level 3 · Data Detective · 100 XP*

Monday, 08:55. The desk that keeps the wall chart is painting it again, one line per
country. "For each country I just want the most recent starter loan it got on its own.
One line, and each country exactly once."

## The question

For every country that has received at least one starter loan made to that country
alone, how many such loans has it had, and what are the details of the most recent one?

## Why it matters

A wall chart is read one line per country. A country that shows up twice, or shows
the wrong loan as its latest, sends someone into a meeting with the wrong picture.

## What to hand back

Only loans made to exactly one country count here; loans shared by several countries,
or with no country recorded, are left out. One row per country, five columns:

1. the country's name
2. how many single-country loans it has had
3. the approval date of its most recent single-country loan, as text in the form
   `YYYY-MM-DD`
4. that loan's status
5. that loan's approved amount, in voltines

"Most recent" goes by approval date. If a country has two loans approved on the same
latest day, take the one with the larger approved amount. Row order does not matter.

Write your query in `save/answers/017.sql`, then run `uv run play.py check`.
