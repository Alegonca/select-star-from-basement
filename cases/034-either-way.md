# Case 034: Either way

*Level 0 · Desk Officer · 100 XP*

Friday, 11:15. Doctor Wobble is choosing pictures for the canteen's new wall, and is holding a jelly very level:
"Food ventures only. I will take one if it is private, or if it is a large one. Either way gets it in."

## The question

Which food ventures are private, or Large in size, or both?

## Why it matters

The wall is about food and nothing else. A venture that gets in on its size alone,
from some other trade, would be up there in a frame before anyone noticed.

## What to hand back

One row per venture, four columns:

1. the venture's approved reference (the LV or QV number)
2. its ownership
3. its size
4. its house money, in voltines

Every venture on the list has the trade `Food`. A venture that is both
private and Large appears once. Largest house money first; where two ventures show
exactly the same amount, the approved reference decides, A to Z.

Write your query in `save/answers/034.sql`, then run `uv run play.py check`.
