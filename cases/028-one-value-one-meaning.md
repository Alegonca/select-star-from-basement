# Case 028: One value, one meaning

*Level 4 · Architect · 100 XP*

Tuesday, 10:40, the Drawing Office. The same engineer has a whiteboard full of arrows:
"Every one of these is a lookup table I would like to split out. Meeting gives the
date, partner ID gives the partner name, and so on. Before I draw them in ink, tell me
which arrows the data really obeys."

## The question

For each proposed rule "the left-hand column decides the right-hand column", how many
distinct left-hand values are there, how many of them appear with more than one
right-hand value, and how many rows sit under those rule-breaking values?

## Why it matters

A lookup table holds one right-hand value per left-hand value. Every value that breaks
the rule is either a correction to make before the split or a reason not to split at all.

## What to hand back

One row for each of these eight rules, four columns:

1. the rule, written exactly as here (table, colon, left-hand column, arrow, right-hand
   column):
   `ventures: Meeting -> MeetingDate`,
   `firms: Code2 -> Country`,
   `venture_tags: Label -> TagID`,
   `loans: PartnerID -> PartnerName`,
   `loans: BatchNumber -> BatchDate`,
   `loans: RegionCode -> Region`,
   `loans: Region -> RegionCode`,
   `loans: AgreementRef -> AgreementType`
2. the number of distinct left-hand values. A missing left-hand value is not a value:
   rows without one are left out of this rule altogether
3. the number of those left-hand values that appear with more than one right-hand value.
   Here a missing right-hand value counts as a value of its own: a left-hand value seen
   once with a right-hand value and once without breaks the rule
4. the number of rows of the table that carry one of the left-hand values counted in
   column 3

Values are compared exactly as published. Show 0 where there is nothing to count. Row
order does not matter.

Write your query in `save/answers/028.sql`, then run `uv run play.py check`.
