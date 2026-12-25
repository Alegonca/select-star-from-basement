# Case 003: Three periods

*Level 0 · Desk Officer · 100 XP*

Wednesday, 16:40. A colleague from the second floor catches you at the coffee machine:
"I'm comparing three stretches of years for a slide tomorrow. Starter loans, by when they were approved. Ten minutes?"

## The question

Split the starter loans by the period in which they were approved. For each period,
how many loans were approved, how much money was approved in total, and how long did a
loan take on average to get from submission to approval?

The periods, by approval date, with both end dates included:

- up to 1979: anything approved on or before 31 December 1979
- 1980 to 1983: 1 January 1980 to 31 December 1983
- 1984 onwards: 1 January 1984 and later

## Why it matters

The periods are reported separately, so a loan that lands in the wrong one shifts both
totals.

## What to hand back

One row per period, four columns:

1. the period, written exactly `up to 1979`, `1980 to 1983` or `1984 onwards`
2. the number of loans approved in it
3. total approved, in voltines
4. the average number of days from submission to approval, to one decimal place. Use the
   dates as written, even where they are not in the usual order. A loan with no submission date still
   counts in columns 2 and 3 but is left out of the average.

Most recent period first.

Write your query in `save/answers/003.sql`, then run `uv run play.py check`.
