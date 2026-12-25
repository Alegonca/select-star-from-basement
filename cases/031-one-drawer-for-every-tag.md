# Case 031: One drawer for every tag

*Level 4 · Architect · BOSS · 200 XP*

Friday, 16:00, the Drawing Office. The last sheet on the table is the tag cabinet, and the
head of the Drawing Office wants it drawn in one piece: "Three lists of tags, two of them
with parents, one without. In the new design there is one tag table, and its parent column
is a real reference: a parent ID that does not open a drawer is not allowed. Draw me the
table, every row of it, and tell me where each tag hangs."

## The question

What does the single tag table look like if it has to hold every tag from
`venture_tags`, `loan_tags` and `loan_topics`, keep every published parent
link exactly as it is, and still satisfy the rule that every parent ID is itself a row of
the table? And for each row: what is the top of its branch, and how far down is it?

## Why it matters

The table is the dimension every tagged report will join to. Its row count, and which
rows exist only to keep the hierarchy whole, decide whether the foreign key can be
switched on at all, and a resolved root per tag is what lets a report roll up without
walking the tree every time.

## What to hand back

Tags are identified by their ID, not their label. No parent link may be dropped, changed
or invented. One row per tag ID in the new table, six columns:

1. the tag ID
2. its label as published; empty (NULL) if no list gives it one
3. its parent tag ID as published; empty (NULL) if no parent is on record for it
4. its root tag ID: the ID reached by following parent links upward until a row that has
   no parent. A row with no parent is its own root
5. its depth: the number of parent links between the row and its root (0 for a row that
   is its own root)
6. `listed` if the ID appears as a tag in at least one of the three lists, `placeholder`
   if the row is there only because another tag names it as its parent

Sorted by tag ID, smallest first.

Write your query in `save/answers/031.sql`, then run `uv run play.py check`.
