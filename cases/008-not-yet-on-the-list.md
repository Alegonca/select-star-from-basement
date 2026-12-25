# Case 008: Not yet on the list

*Level 1 · Analyst · 100 XP*

Thursday morning. A colleague planning next year's starter loan letters stops by with a
coffee: "Before I write to anyone, I want to know how many registered firms have not yet
been a delivery partner on a starter loan. Split by type, please. It decides who gets the first letter."

## The question

For each type of registered firm, how many firms are there, and how many of them
have not yet been the delivery partner on a starter loan?

## Why it matters

The letters are planned around who has not yet been involved. Finding who is absent from a
list is a different exercise from finding who is on it, and it fails in quieter ways.

## What to hand back

One row per firm type, three columns:

1. the firm type
2. the number of registered firms of that type
3. how many of those have not yet been the delivery partner on any starter loan. A loan
   counts whatever its status.

Any order.

Write your query in `save/answers/008.sql`, then run `uv run play.py check`.
