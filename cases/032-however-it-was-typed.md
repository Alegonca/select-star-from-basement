# Case 032: However it was typed

*Level 0 · Desk Officer · 100 XP*

Monday, 08:40, your first morning. A records clerk puts her head round the door with a trolley behind her:
"The payments desk wants the folders of every grand opening loan that is being paid out. I need a pull list before the trolley goes up at ten."

## The question

Which starter loans with the status Paying Out have the words grand opening in their title?

## Why it matters

Whatever is missing from the list stays on the shelf when the trolley leaves. The titles were
typed by many hands, in more than one style.

## What to hand back

One row per loan, three columns:

1. the loan's ID
2. its title, as published
3. the amount approved, in voltines

Only loans whose status is `Paying Out`. The two words can sit anywhere in the title and in
any capitalisation: `Grand Opening`, `grand opening` and `GRAND OPENING`
all count. Any order.

Write your query in `save/answers/032.sql`, then run `uv run play.py check`.
