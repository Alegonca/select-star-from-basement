# Case 050: All the string

*Level 4 · Architect · 100 XP*

Monday, 15:00, the Drawing Office. Professor Perm has every cabinet drawn on one sheet and is running red string between them,
with pins, some of which are now in the hair: "Every line says that a number written in this drawer opens that one. Twelve lines. Before I
nail anything down, which ones hold when you pull?"

## The question

For each of the twelve proposed links between cabinets, how many rows carry no number at all, how many carry a number
that leads nowhere, and can the link be declared as it stands?

## Why it matters

A database will accept an empty link if you let it, and refuse a wrong one whatever you say. The two are often
counted together, and only one of them needs the string cut.

## What to hand back

One row for each of these twelve links, five columns:

1. the link, written exactly as here:
   `payments.VentureID -> ventures`, `results.VentureID -> ventures`,
   `votes.VentureID -> ventures`, `votes.StaffID -> staff`,
   `visits.VisitorID -> staff`, `visits.CountryID -> countries`,
   `letters.VentureID -> ventures`, `letters.AnsweredBy -> staff`,
   `expenses.VisitID -> visits`, `meetings.ChairID -> staff`,
   `venture_firms.FirmID -> firms`, `loans.FirmID -> firms`.
   The number on the left opens the column of the same kind on the right: `VentureID`, `StaffID`, `CountryID`, `VisitID` or `FirmID`
2. the number of rows on the left
3. how many of them have nothing written there
4. how many have a number that is not found on the right
5. the verdict: `cut` if column 4 is above 0; otherwise `loose` if column 3 is above 0; otherwise `tight`

Show 0 where there is nothing to count. Row order does not matter.

Write your query in `save/answers/050.sql`, then run `uv run play.py check`.
