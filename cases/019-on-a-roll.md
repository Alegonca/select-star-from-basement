# Case 019: On a roll

*Level 3 · Data Detective · 100 XP*

Friday, 10:05. The meetings office is drafting a retrospective and someone has a hunch:
"A few firms seem to bring something to every single meeting for a while, then
pause. Can you show me the runs? Who had ventures approved meeting after meeting?"

## The question

Which registered firms have had at least one venture approved at three or more
meetings in a row, and for each such run: where did it start, where did it end, and
how much did it carry?

## Why it matters

A count of approvals per firm hides the rhythm. Runs show who has had a steady pipeline
and when, which is what the retrospective wants to describe.

## What to hand back

"In a row" is measured on the meetings at which at least one venture was
approved, taken in date order. A meeting number that has no approvals at all is not a
meeting for this purpose and does not break anyone's run.

One row per run of three or more meetings (a firm can appear more than once), six
columns:

1. the firm's short name
2. the first meeting of the run, as its label (for example `M.51`)
3. the last meeting of the run, as its label
4. the number of meetings in the run
5. the number of ventures the firm had approved during the run
6. the total house money of those ventures, in voltines

Longest runs first; runs of equal length by short name from A to Z; and if the same firm
has two runs of equal length, the later one first.

Write your query in `save/answers/019.sql`, then run `uv run play.py check`.
