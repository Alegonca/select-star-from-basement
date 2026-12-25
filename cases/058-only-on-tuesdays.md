# Case 058: Only on Tuesdays

*Level 2 · Senior Analyst · 100 XP*

Tuesday, 10:00. Montague Montage learned insurance over the weekend and is already the best at it. "Your
guarantee holds on Tuesdays," says Montague. "It says so here, under the staple. So it does not run for two years. It runs for some Tuesdays. I want to
know how many. And there is one that only holds on Fridays, with both fingers crossed."

## The question

For every deal whose mechanism holds on one day of the week only, on how many days does it hold?

## Why it matters

A cover of two years sounds generous. The people who signed for it would like the number of days on
which they are allowed to have a problem.

## What to hand back

A deal runs from the day it was signed to the day it is due, both days included. It holds on the days in between that fall on its
mechanism's own day of the week, and on the first and last day too, if those do.

One row per such deal, five columns:

1. the deal's number (its DealID)
2. the name of the mechanism
3. the day of the week on which it holds, as it is written
4. the number of days the deal runs, first and last included
5. the number of those days on which it holds

Most days of cover first; where two are level, by the deal's number.

Write your query in `save/answers/058.sql`, then run `uv run play.py check`.
