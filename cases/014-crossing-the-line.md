# Case 014: Crossing the line

*Level 2 · Senior Analyst · 100 XP*

Friday, just before lunch. Kevin Fourthnote is writing a song for next week's anniversary and appears at your desk, already humming:
"I want one line per milestone: 'this was the venture that took the total past five billion'. Which ventures were they?"

## The question

Line up every venture in the order it was approved and keep a running total of house
money. Which venture carried that running total to each 5 billion voltine mark?

## Why it matters

A milestone gets quoted for years. Many ventures are approved at the same meeting, so
"the venture that crossed the line" only means something if the queue is unambiguous.

## What to hand back

The queue runs by meeting date, earliest first. Ventures approved at the same
meeting line up by approved reference in alphabetical order (so LV references come before
QV references).

One row per 5 billion voltine mark reached so far (5, 10, 15 and so on), four columns:

1. the mark, in billions of voltines, as a number (5, 10, ...)
2. the approved reference of the venture whose approval first brought the running total
   to or past that mark
3. the date of the meeting that approved it, as text in YYYY-MM-DD form
4. the running total of house money immediately after that venture, in voltines

Largest mark first.

Write your query in `save/answers/014.sql`, then run `uv run play.py check`.
