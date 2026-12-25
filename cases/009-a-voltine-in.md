# Case 009: A voltine in

*Level 1 · Analyst · 100 XP*

Friday, 11:00. An economist preparing a paper for the top floor catches you in the corridor: "Do
ventures in several countries bring in more outside money than ventures in one? I have
heard it said both ways, and I need the number before the draft goes out at two."

## The question

Group the ventures by how many countries each one covers: one, two to five, or
six and more. For every house voltine that went into each group, how many voltines of outside money
came with it?

## Why it matters

"Outside money per house voltine" is a number people repeat, and there is more than one way to
compute something that goes by that name. The paper is about the money as a whole.

## What to hand back

One row per group, four columns:

1. the group, written exactly as `1`, `2-5` or `6+`
2. the number of ventures
3. total house money, in voltines
4. outside money voltines per house voltine for the group as a whole, to two decimal places

Any order.

Write your query in `save/answers/009.sql`, then run `uv run play.py check`.
