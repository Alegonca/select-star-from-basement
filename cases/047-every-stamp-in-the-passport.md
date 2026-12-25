# Case 047: Every stamp in the passport

*Level 3 · Data Detective · 100 XP*

Wednesday, 13:15. Montague Montage has learned engraving since breakfast and is making small gold plaques: "For
the firms you people have seen everywhere. Every
country they work in, somebody from the house has been, looked round and had a sandwich. Miss one country and
there is no plaque. I need the names spelt right and the day it was finished."

## The question

For which firms has somebody visited a venture of theirs in every single country their ventures reach,
and when was the last of those countries seen for the first time?

## Why it matters

A plaque is hard to take back. A visit to the same country for somebody else's venture does not
count, and neither do six visits to the same nice island.

## What to hand back

A country counts for a firm if at least one of its ventures reaches it. It has been seen for that firm if there is
a visit made in that country to one of the firm's ventures, whenever it was made.

Only firms whose ventures reach at least two different countries, and only those with all their countries seen. Four columns:

1. the firm's short name, as written on its ventures
2. the number of different countries its ventures reach
3. the number of visits to its ventures in all, repeat visits included
4. the day its list was completed: for each country take the earliest visit, and take the latest of those days, as `YYYY-MM-DD`

Most countries first; equal numbers by short name A to Z.

Write your query in `save/answers/047.sql`, then run `uv run play.py check`.
