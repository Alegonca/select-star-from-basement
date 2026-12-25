# Case 041: Full marks

*Level 0 · Desk Officer · 100 XP*

Tuesday, 15:30. Trixie Highscore has got hold of the visit cards and is pinning them up as a high score
table, one row per floor: "People go and look at the ventures, and give them a score out of ten. Some come back and forget the score. I
want to know what each floor makes of each trade. The Archive is said to be hard to please."

## The question

For each floor and each trade, how many visits did people from that floor make to ventures of
that trade, how many of those visits were given a score, and what is the average score?

## Why it matters

A nought here means somebody went, looked and gave it nought. An empty box means somebody
went and forgot. The wall has room for both, but they are not the same card.

## What to hand back

One row per combination of floor and trade that has at least one visit, five columns:

1. the floor the visitor belongs to
2. the trade of the venture visited
3. the number of visits
4. the number of those visits with a score on record. A score of 0 is a score.
5. the average of the scores on record, to one decimal place

Sorted by floor A to Z, then by trade A to Z.

Write your query in `save/answers/041.sql`, then run `uv run play.py check`.
