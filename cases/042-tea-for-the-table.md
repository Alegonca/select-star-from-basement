# Case 042: Tea for the table

*Level 1 · Analyst · 100 XP*

Thursday, 11:00. Dazzle Pemberton is jogging beside the tea trolley, which has not been easy for the trolley: "Every meeting has tea. I have the cups
written down. What I have never had is a sheet with the cups on the left and what came of them
on the right. Year by year. All the meetings, mind. They drink just as much when they decide nothing."

## The question

For each year, how many meetings were held and how many cups of tea were served, and next to
that, how many ventures were approved and how many votes were cast against them?

## Why it matters

The cups are ordered from this sheet. A cup counted once for every venture on the agenda, or
once for every hand in the air, is a cup somebody has to wash.

## What to hand back

One row per year in which a meeting was held, five columns:

1. the year the meeting was held, as a number
2. the number of meetings, including any at which nothing was approved
3. the number of cups served
4. the number of ventures approved at those meetings (0 if none)
5. the number of votes `Against` cast on those ventures (0 if none)

Earliest year first.

Write your query in `save/answers/042.sql`, then run `uv run play.py check`.
