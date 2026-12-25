# Case 023: Three or more

*Level 0 · Desk Officer · 100 XP*

Wednesday, 9:15. The Baron of Blazers arrives sideways, preparing a talk for new arrivals:
"I want the meetings where the private ventures turned up in force, say three ventures or more, and what the whole meeting looked like on those days."

## The question

Which meetings approved at least three private ventures? For each
of those meetings, how many ventures were approved in all, how many of them
were private, and how much house money did the meeting approve in total?

## Why it matters

The talk compares the private ventures with the full agenda of the same meeting.
A picture of the whole meeting has to include the public ventures too.

## What to hand back

One row per meeting with at least three private ventures, four
columns:

1. the meeting, as labelled in the data (for example `M.61`)
2. the number of ventures approved at that meeting, public and private together
3. the number of those that are private
4. total house money of all ventures approved at that meeting, in voltines

Earliest meeting first.

Write your query in `save/answers/023.sql`, then run `uv run play.py check`.
