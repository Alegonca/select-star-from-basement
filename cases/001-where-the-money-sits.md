# Case 001: Where the money sits

*Level 0 · Desk Officer · 100 XP*

It's 9:10 on a Monday. A colleague from the starter loans team leans over your screen:
"I have a call at ten. People keep asking how requested, approved and paid out compare.
Can you break it down by where each loan stands?"

## The question

For each starter loan status, how many loans are there, how much money was requested
and how much approved in total, and what share of the approved money has been paid out?

## Why it matters

Requested, approved and paid money are three different things, and the distance
between them looks very different depending on where a loan is in its life. A
loan approved last month has had little time to be paid.

## What to hand back

One row per status, five columns:

1. the status
2. the number of loans
3. total requested, in voltines
4. total approved, in voltines
5. total paid out as a percentage of total approved, to one decimal place

The table goes on a slide, so no blanks: where a status has no amounts on record to add
up, show 0.

The status with the most loans first.

Write your query in `save/answers/001.sql`, then run `uv run play.py check`.
