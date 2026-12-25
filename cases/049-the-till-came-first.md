# Case 049: The till came first

*Level 3 · Data Detective · 100 XP*

Friday, 11:40. Chip Cufflink has a theory, a doughnut and a telephone with a handle: "First you lend them the money
for a till. Later on they come back with a venture. That is the idea of a starter loan, anyway. I would like to know how often
it happened in that order. Same firm, same country."

## The question

For each place a registered firm has a venture, had the same firm already handled a starter loan in the same country
before its first venture there?

## Why it matters

The two sets of records have never been introduced. They share a firm and they share a
country, and the answer is only true when they share both at once.

## What to hand back

Work with firm and country together: each registered firm, with each country at least one of its ventures reaches, counts as one
place. Its first venture there is dated by the earliest meeting that approved one. Its first starter loan there is the
earliest approval of a loan in that country on which that firm is the partner, whatever the loan's status.

One row per type of firm, five columns:

1. the type of firm
2. the number of places
3. places where the first starter loan was approved before the day of the first venture
4. places where there was a starter loan, but the first came on that day or later
5. places with no starter loan by that firm in that country

Columns 3 to 5 add up to column 2. Firms that are not on the list of registered firms are left out. Most places first.

Write your query in `save/answers/049.sql`, then run `uv run play.py check`.
