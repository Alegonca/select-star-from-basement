# Case 044: Back for the biscuits

*Level 1 · Analyst · 100 XP*

Friday, 14:45. Barry Autocue has been handed the visitors' book and is reading it out, with a pause for the weather: "Some of these people
left us years ago. They still come to the meetings. They sit down, they have a biscuit, and I am told they vote. I do not mind. I
would only like to know how many name badges to keep."

## The question

For each floor, how many people have left, how many of those came back and voted at a meeting
after the day they left, and how many votes did they cast there?

## Why it matters

Every floor gets a line in the book, including any that nobody came back to. Everyone voted
while they still worked here too, and those votes are nobody's business today.

## What to hand back

One row per floor, four columns:

1. the floor
2. the number of people of that floor with a leaving date on record
3. how many of them have at least one vote on a venture whose meeting was held after their leaving date
4. the number of such votes. A vote `Out for tea` is on the sheet, so it counts.

Show 0 where there is nothing to count. Sorted by floor A to Z.

Write your query in `save/answers/044.sql`, then run `uv run play.py check`.
