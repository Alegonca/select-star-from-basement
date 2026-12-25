# Case 010: Two ledgers

*Level 1 · Analyst · BOSS · 200 XP*

Monday, 8:30, the week of the data review. The colleague who keeps the firm ledger
has a list to finish by noon: "The firm records publish a venture count and a
money total for each firm. The venture list lets you work out the same two numbers.
I want every firm where the two do not agree. All of them, whichever side is larger."

## The question

For which firms do the published number of ventures and published house money
disagree with what the list of ventures itself adds up to, and by how much?

## Why it matters

Two lists kept for two purposes, and brought up to date on different days, can differ for
quite ordinary reasons. Nobody is asking which one is right; the first step is a complete
list of where they differ. A gap belongs to the two lists, not to the firm.

## What to hand back

One row per firm where the two sides disagree, six columns:

1. the firm's short name
2. ventures according to the firm's published record
3. ventures counted from the list of ventures
4. house money according to the firm's published record, in voltines
5. house money added up from the list of ventures, in voltines
6. the gap: column 4 minus column 5

A firm that is missing from one side counts as 0 on that side, for both the count and
the money. Two sides disagree when the counts differ, or the money differs by more than
one voltine. Firms where they agree are left out.

Biggest gap first, whatever its sign; equal gaps in alphabetical order of short name.

Write your query in `save/answers/010.sql`, then run `uv run play.py check`.
