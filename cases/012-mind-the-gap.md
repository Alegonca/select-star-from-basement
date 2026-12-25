# Case 012: Mind the gap

*Level 2 · Senior Analyst · 100 XP*

Tuesday, 8:40. An analyst from the far end of the floor catches you at the coffee machine:
"I'm presenting on private money for food at eleven. I need the year-on-year swings, and I need them to be right."

## The question

Year by year from 1975 to 1986, how many private food ventures were approved,
how much house money did they receive, and how did that money change from the year before?

## Why it matters

Private food is a narrow slice of the records. In a thin series, the
story is as much about the quiet years as the busy ones.

## What to hand back

One row for every calendar year from 1975 to 1986, twelve rows in all, whether or not
anything was approved that year. A venture belongs to the year of the meeting that
approved it. Four columns:

1. the year, as a number
2. the number of private food ventures approved that year (0 if none)
3. their total house money, in voltines (0 if none)
4. the change in that total compared with the calendar year immediately before, in voltines:
   this year minus the previous year, negative when the money fell. Leave it empty for 1975,
   which has no year before it.

Latest year first.

Write your query in `save/answers/012.sql`, then run `uv run play.py check`.
