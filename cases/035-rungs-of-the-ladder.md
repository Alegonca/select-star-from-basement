# Case 035: Rungs of the ladder

*Level 1 · Analyst · 100 XP*

Tuesday, 9:45. Madame Synthia has drawn a ladder on the whiteboard and left the rungs empty, having seen
them empty in the calculator: "Income groups, one light at the bottom, four at the top. How many countries stand on each,
and how many of them does our work reach?"

## The question

For each income group, how many countries are there, how many of them have at least one
venture, and how many different ventures reach the group?

## Why it matters

The Atlas Office measures what a country earns in lights, like the level on a tape deck: one
light for little, four for plenty. They have an
order, and a list in any other order hides the pattern the seminar is about.

## What to hand back

One row per income group in the list of countries, four columns:

1. the income group, as written in the list of countries
2. the number of countries in the group
3. the number of those countries with at least one venture
4. the number of different ventures that include at least one country of the group

Bottom rung first: `One light`, `Two lights`, `Three lights`,
`Four lights`.

Write your query in `save/answers/035.sql`, then run `uv run play.py check`.
