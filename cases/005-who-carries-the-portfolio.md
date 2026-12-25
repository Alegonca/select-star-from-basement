# Case 005: Who carries the portfolio

*Level 0 · Desk Officer · BOSS · 200 XP*

Friday, 8:30. An adviser from the top floor has a pre-meeting at eleven and writes:
"How is the portfolio spread across overseas firms, chains and family firms, and how much outside money comes with each? I need numbers I can defend."

## The question

For each type of registered firm, how many different firms have at least one
venture, how many ventures do they have, how much house money do those ventures
carry, and how many voltines of outside money come with each house voltine?

## Why it matters

How the portfolio splits between kinds of firm is a question that keeps coming back.
The adviser will add up the rows, and the totals have to equal the whole portfolio.

## What to hand back

One row per firm type, five columns:

1. the firm type, as given in the list of registered firms. Ventures whose
   firm does not appear in that list go together in one row labelled `Not listed`.
2. the number of different firms with at least one venture
3. the number of ventures
4. total house money of those ventures, in voltines
5. voltines of outside money per voltine of house money for the group as a whole, to two
   decimal places

Build every figure from the ventures themselves, not from totals published per
firm. Most ventures first.

Write your query in `save/answers/005.sql`, then run `uv run play.py check`.
