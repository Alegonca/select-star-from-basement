# Case 020: The missing parents

*Level 3 · Data Detective · BOSS · 200 XP*

Tuesday, 14:30. The indexing desk is tidying the tags used on
ventures, and their lead has a question: "Lots of tags point up to a parent
that I cannot find anywhere in the list. Before I chase the labels, tell me which of
those missing parents matter most: how much sits underneath each one?"

## The question

Looking only at the tags attached to ventures: for every parent tag that is
pointed to but never appears as a tag itself, how many tags sit beneath it, how many
ventures carry at least one of those tags, and how much house money do those
ventures represent?

## Why it matters

A missing parent with two rarely used tags under it can wait. One that sits above a whole
branch used by half the portfolio is the first label to recover.

## What to hand back

A parent is "missing" when some tag on a venture names it as its parent, but no
venture carries a tag with that ID. Tags are identified by their ID, not their
label. One row per missing parent, five columns:

1. the missing parent's tag ID
2. the number of distinct tags that name it directly as their parent
3. the number of distinct tags anywhere beneath it: its direct children, their children,
   and so on down, counted together
4. the number of distinct ventures carrying at least one of the tags counted
   in column 3
5. the total house money of those ventures, in voltines, each venture
   counted once

Most ventures first; ties by tag ID, smallest first.

Write your query in `save/answers/020.sql`, then run `uv run play.py check`.
