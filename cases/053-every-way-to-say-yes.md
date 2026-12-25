# Case 053: Every way to say yes

*Level 0 · Desk Officer · 100 XP*

Tuesday, 9:05. Chip Cufflink has a catalogue under one arm and the telephone under the other. "Shares, loans, a
napkin. This house can pay for a thing twenty-four ways and I sell all of them," says Chip. "I want a list for the wall. Which ones do
people sign, and which ones have I been carrying around since 1975?"

## The question

For every way of paying in the catalogue, how many deals have been signed that use it, and how large was the
largest of them?

## Why it matters

The ones that nobody has ever signed are coming out of the catalogue, so they have to be on the list. A list without
them would look finished.

## What to hand back

One row for every mechanism in the catalogue, used or not. Four columns:

1. the name of the mechanism
2. its kind
3. the number of deals signed with it (0 if there are none)
4. the largest amount of any of those deals, left empty if there are none

Most deals first; where two are level, by name, A to Z.

Write your query in `save/answers/053.sql`, then run `uv run play.py check`.
