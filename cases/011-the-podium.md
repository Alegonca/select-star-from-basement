# Case 011: The podium

*Level 2 · Senior Analyst · 100 XP*

Thursday, late afternoon. Barry Autocue rings your extension, from the next desk:
"I'm building a page called 'Our Biggest Ideas' and the printer needs the names by tonight. Who's on the podium?"

## The question

Within each trade, and separately for public and private ventures, which
ventures make the top three by house money?

## Why it matters

A podium has three steps, but the data does not always have three clear front-runners. Whoever
gets left off a printed page because of a coin toss will notice.

## What to hand back

One row per venture on a podium, five columns:

1. the trade
2. the ownership
3. the venture's position within its trade and ownership, by house money (the part of
   the total that is not outside money), largest first. Ventures with exactly the same amount share a
   position, and the positions after them are skipped, as in a race: two ventures level
   in second place are both 2 and the next one is 4. Everyone in position 1, 2 or 3 is
   on the podium, however many that turns out to be.
4. the venture's approved reference (the LV or QV number)
5. its house money, in voltines, as published

Sorted by trade A to Z, then ownership A to Z, then position, then reference A to Z.

Write your query in `save/answers/011.sql`, then run `uv run play.py check`.
