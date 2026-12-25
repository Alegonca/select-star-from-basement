# Case 046: After the ribbon

*Level 2 · Senior Analyst · 100 XP*

Tuesday, 9:30. Vince Velour is going on the road with a clipboard and very comfortable trousers: "You say yes, there is a
ribbon, and then somebody goes to see whether it opened. I want to know how long you leave it.
Family firms, chains, overseas. And do not count the times people went to look before you said yes. That
is only curiosity."

## The question

For each type of firm, how many ventures were approved, how many of them have been visited since,
how long after the approval was the first of those visits, and how many are still waiting for one?

## Why it matters

There is time for one round of visits before the trousers catch on something. It will go to
whoever has waited, so those with no visit have to be on the sheet.

## What to hand back

One row per type of the venture's firm, as given in the list of registered firms. Ventures whose firm is not on
that list go together in a row labelled `Not listed`. Five columns:

1. the type of firm
2. the number of ventures
3. the number of ventures with at least one visit on or after the day of the meeting that approved them
4. the median number of days from that meeting to the first such visit, to one decimal place,
   over the ventures counted in column 3
5. the number of ventures with no such visit

Most ventures first.

Write your query in `save/answers/046.sql`, then run `uv run play.py check`.
