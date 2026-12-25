# Case 048: Kindred spirits

*Level 3 · Data Detective · 100 XP*

Thursday, 12:30, the canteen. The Stereo twins are doing the seating plan for the annual dinner, Left with the pencil and Right with the
rubber: "Eleven years of
votes, and we still put the wrong two together. Find us the ones who always raise the same hand. And
the ones who never do. We will put a plant between those."

## The question

Which pairs of colleagues have voted on the same ventures most often, and how often did the two of them vote
the same way?

## Why it matters

Two people who were both out for tea have not agreed on anything. And there is one chair for each pair of neighbours to
argue over, so nobody should be sitting next to themselves.

## What to hand back

Only votes `For` and `Against` count. A pair is two different people who both cast such a vote on the same
venture. Only pairs who share at least 80 ventures in that sense.

One row per pair, each pair once, five columns:

1. the name of the one whose name comes first in the alphabet
2. the name of the other
3. the number of ventures on which both cast a vote `For` or `Against`
4. on how many of those the two voted the same way
5. column 4 as a percentage of column 3, to one decimal place

Highest percentage first; equal percentages by the first name, then the second, A to Z.

Write your query in `save/answers/048.sql`, then run `uv run play.py check`.
