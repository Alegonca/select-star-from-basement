# Case 051: The guest list

*Level 1 · Analyst · 100 XP*

Thursday, 17:20. The receptionist has a list of people who come to the meetings without being
staff, and a biscuit tin with a very clean bottom: "The one on roller skates I remember. The one
who came by fax I had to flatten. Who are they all, who asked them, and do they at least write to us?"

## The question

For each of the regulars, how many meetings have they turned up to, at how many of those had nobody invited
them, how many biscuits did they take, and how many letters have they signed?

## Why it matters

The tin is filled according to this list. A guest who writes a great many letters does not,
by that alone, eat a great many biscuits.

## What to hand back

One row for every one of the regulars, five columns:

1. the name
2. the number of meetings they turned up to
3. at how many of those they had not been invited
4. the number of biscuits they took, all meetings together
5. the number of letters they signed

Show 0 where there is nothing to count. Most biscuits first; equal numbers by name A to Z.

Write your query in `save/answers/051.sql`, then run `uv run play.py check`.
