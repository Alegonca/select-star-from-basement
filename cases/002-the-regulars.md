# Case 002: The regulars

*Level 0 · Desk Officer · 100 XP*

Tuesday, just after lunch. Luna Legwarmer is standing on one warm leg and one cold one, writing a note on customers who
come back: "Anybody can sell a digital sundial once. I want one line per trade on how many of its customers
are regulars. It goes to the director at four."

## The question

For each venture trade, how many ventures are there, how many of them actually report the
share of their customers who are regulars, and what is the average share among those that do?

## Why it matters

A trade where few ventures report anything can look as if nobody ever goes back, when
most have simply not reported a figure. The note has to tell those two stories apart.

## What to hand back

One row per trade, four columns:

1. the trade
2. the number of ventures
3. the number of ventures that report a share of regulars. Treat a share of zero the same as a
   blank: not reported.
4. the average share across the ventures that report one, as a percentage to one
   decimal place (for example 37.5)

Trade with the most ventures first.

Write your query in `save/answers/002.sql`, then run `uv run play.py check`.
