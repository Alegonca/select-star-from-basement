# Case 057: The old loan in a new hat

*Level 3 · Data Detective · 100 XP*

Monday, 11:15, the Archive. Hank Hologram can only be seen from the left, which is also the side on which the old
contracts are kept. "This one was a napkin," says Hank, shimmering. "When it fell due they turned it into a swap for toasters. When that fell due they turned it into
a handshake. It is the same money. Follow it for me. I tend to pass through things."

## The question

Which deals have been renewed at least twice, one after the other, and what did each begin and end as?

## Why it matters

On paper each renewal is a new deal, paid for and signed. Somebody would like to know which money has been going
round the longest without once going home.

## What to hand back

A deal can name the deal it renews. Follow the line from the first deal, which renews nothing, to the last one, which nothing renews. Only lines of three deals or
more. One row per line, six columns:

1. the number of the first deal (its DealID)
2. the name of the venture
3. the number of deals in the line, the first included
4. the name of the mechanism the line began with
5. the name of the mechanism it ended with
6. the day the last deal was signed, as it is written

Longest line first; where two are level, by the number of the first deal.

Write your query in `save/answers/057.sql`, then run `uv run play.py check`.
