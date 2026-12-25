# Case 030: Dates in disguise

*Level 4 · Architect · 100 XP*

Thursday, 11:30, the Drawing Office. The column list for the new schema is pinned to the
wall with one row of question marks: "All eight of these are stored as text today. For
each one I have to write DATE or TIMESTAMP, and NULL or NOT NULL. I am not guessing from
the look of the first row."

## The question

For each of the eight text columns that hold dates, how complete is it, what period does
it span, and does it ever carry a real time of day?

## Why it matters

The type is a promise. Declare a column NOT NULL and the first empty value stops the
load; declare a TIMESTAMP where only days were ever recorded and every report downstream
starts worrying about time zones that were never there.

## What to hand back

One row for each of these eight columns: `ventures.MeetingDate`,
`ventures.LastEditedOn`, `firms.RegisteredOn`,
`loans.SentOn`, `loans.ApprovedOn`, `loans.BatchDate`,
`loans.SignedOn`, `loans.StartedOn`. Eight columns:

1. the column, written `table.column` exactly as above
2. the number of rows in its table
3. the number of rows where the value is missing
4. column 3 as a percentage of column 2, rounded to one decimal
5. the earliest calendar day present, taking the day exactly as written (no time-zone
   conversion), as a date or as text in the form `YYYY-MM-DD`
6. the latest calendar day present, same form
7. the number of values that carry a time of day other than midnight; a value with no
   time part at all counts as not carrying one
8. the proposed type: `TIMESTAMP` if column 7 is above zero, otherwise `DATE`

Highest share missing first; ties by column 1 from A to Z.

Write your query in `save/answers/030.sql`, then run `uv run play.py check`.
