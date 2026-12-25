# Case 054: Belt and braces

*Level 1 · Analyst · 100 XP*

Wednesday, 14:10. Vince Velour does not own a belt and is suspicious of people who wear one with braces. "Some
of these ventures," says Vince, "have a loan, and then some shares, and then a promise on top. I call that nerves. Which trade is the most
nervous, and how much money are we talking about?"

## The question

For each trade, how many ventures are there, how many of them are paid for in more than one way, and how much
house money do those ventures have between them?

## Why it matters

The cashier will hold the money figure against the ventures' own files. Money that is counted once per signature
will be sent back with a note.

## What to hand back

More than one way means at least two different mechanisms among a venture's deals, whatever their kind and whenever
they were signed. Two plain loans to one venture are one way, twice.

One row per trade, four columns:

1. the trade
2. the number of ventures in it, with or without any deal
3. the number of those paid for in more than one way
4. the house money of the ventures in column 3, from the ventures' own records, in voltines

Trades in alphabetical order.

Write your query in `save/answers/054.sql`, then run `uv run play.py check`.
