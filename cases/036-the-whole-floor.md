# Case 036: The whole floor

*Level 3 · Data Detective · 100 XP*

Thursday, 8:50. The caretaker is planning a fire drill and holds the staff list at arm's
length: "I know who runs each floor. I need everyone below them, all the way down. Some
of the people in the middle have moved on, mind, and nobody has redrawn the lines."

## The question

For each head of a floor, how many people work directly under them today, how many work
under them in all, at any distance, and what do those people's salaries come to?

## Why it matters

A list of direct reports misses most of a floor. And when a senior clerk leaves, the
clerks below do not leave with them: they still have to be counted at the assembly point.

## What to hand back

The heads of floors are the people who report directly to the one person in the building
who reports to nobody. Somebody works here today if no leaving date is on record for them.
Every link between a person and their manager stands as recorded, even where the manager
has since left: those below still belong to the floor.

One row per head, five columns:

1. the head's name
2. their floor
3. how many people working here today report directly to them
4. how many people working here today are below them in all, at any distance (not counting
   the head)
5. the total salary of the people counted in column 4, in voltines

Most people first; equal numbers by the head's name, A to Z.

Write your query in `save/answers/036.sql`, then run `uv run play.py check`.
