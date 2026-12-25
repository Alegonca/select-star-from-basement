# Case 018: One size fits several

*Level 3 · Data Detective · 100 XP*

Wednesday, 11:20. A new colleague from the Registry is preparing an induction
deck: "I want one small table: for each venture size, how many firms are registered
for it, and how much of a gamble they may take. Should be quick?"

## The question

For each venture size a firm can be registered for (Micro, Small, Medium, Large), how
many registered firms are there, and how do they split by the risk class
in their registration?

## Why it matters

Size and risk class together describe what a firm is registered to propose. Whether
the larger sizes go hand in hand with the higher risk classes is easier to see in a
grid than in a list of a hundred and more firms.

## What to hand back

One row per size, six columns:

1. the size: `Micro`, `Small`, `Medium` or `Large`
2. the number of firms registered for that size
3. how many of them have Bold in their registration
4. how many have Fair
5. how many have Mild
6. how many have no Bold, Fair or Mild at all, only a punt level

A firm registered for more than one size counts once under each of its sizes. Firms
with no size recorded are left out. Show 0 where there is nothing to count. Row order does
not matter.

Write your query in `save/answers/018.sql`, then run `uv run play.py check`.
