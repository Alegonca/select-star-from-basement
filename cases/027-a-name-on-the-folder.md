# Case 027: A name on the folder

*Level 4 · Architect · 100 XP*

Monday, 09:10, the Drawing Office. The engineer redrawing the loans cabinet has three
people at the desk, each sure they know what identifies a loan: "One says the agreement
reference, one says the file link, one says title plus submission date. I need a primary key by
noon. Which of these would actually hold?"

## The question

In the `loans` table, which of the proposed columns or column combinations could serve
as a key: no loan missing any part of it, and no two loans sharing it? For each proposal,
how many loans stand in the way?

## Why it matters

A primary key that is sometimes empty, or that two loans share, is rejected by the
database on the first load. Knowing how many rows break each proposal says whether it is
a data fix or a dead end.

## What to hand back

One row for each of these eight proposals, four columns:

1. the proposal, written exactly as here: `LoanID`, `FileLink`, `AgreementRef`,
   `LoanTitle`, `AgreementRef + ApprovedOn`,
   `AgreementRef + SentOn`, `LoanTitle + SentOn`,
   `AgreementRef + LoanTitle + SentOn`
2. the number of loans where at least one column of the proposal is missing
3. among the loans with no part missing: the number of loans whose value (or
   combination of values) is also carried by at least one other such loan. Count the
   loans involved, all of them, not the repeated values and not the surplus
4. `key` if columns 2 and 3 are both zero, otherwise `not a key`

Values are compared exactly as published: upper and lower case are different values.
Show 0 where there is nothing to count. Row order does not matter.

Write your query in `save/answers/027.sql`, then run `uv run play.py check`.
