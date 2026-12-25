# Case 022: In so many words

*Level 0 · Desk Officer · 100 XP*

Tuesday, 10:05. Vince Velour is writing an advertisement for the back of a bus:
"Everything is deluxe this year. I only want the ventures that say it on the tin. How many have deluxe in the name, per trade? The bus leaves at one."

## The question

For each venture trade, how many ventures are there, how many of them have the word
deluxe in their name, and how much house money do those carry?

## Why it matters

The bus will quote the count. Venture names were typed by many hands,
in more than one style.

## What to hand back

One row per trade, four columns:

1. the trade
2. the number of ventures
3. the number of ventures whose name contains `deluxe`, however it is capitalised
   (`Deluxe`, `deluxe` and `DELUXE` all count)
4. total house money of the ventures counted in column 3, in voltines. If there are none,
   show 0.

A trade with no such venture still gets its row. Any order.

Write your query in `save/answers/022.sql`, then run `uv run play.py check`.
