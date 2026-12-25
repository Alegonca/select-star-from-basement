# Case 013: Between the dates

*Level 2 · Senior Analyst · 100 XP*

Wednesday, 16:00. Walter Rewind has watched the starter loans backwards and has a question:
"Has the time between the dates on a loan changed over the years? I would like numbers, not a feeling."

## The question

For the starter loans approved in each year, how long did it typically take to get from
submission to approval, how long from approval to start, and how many loans have
no start date at all?

## Why it matters

The answer depends on which leg of the journey you measure, and on what you do with the
loans whose dates are missing or do not line up. A few dates are not in the usual order,
and the answer should not lean on them. It describes the records, not how hard anyone worked.

## What to hand back

One row per year of approval, covering every starter loan whatever its status. Five columns:

1. the year the loans were approved, as a number (dates taken as written, with no
   time-zone conversion)
2. the number of loans approved that year
3. the median number of days from submission to approval, to one decimal place. Only
   loans that have both dates, with approval on or after submission, count towards this
   median (same day counts as 0 days).
4. the median number of days from approval to start, to one decimal place. Only
   loans that have a start date on or after their approval date count towards
   this median.
5. the number of loans approved that year with no start date recorded

Latest year first.

Write your query in `save/answers/013.sql`, then run `uv run play.py check`.
