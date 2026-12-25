# Case 025: Any, all or flagged

*Level 1 · Analyst · 100 XP*

Wednesday, 15:10. A colleague is writing the islands paragraph of the starter loans
yearbook: "Each loan carries its own island tick box, and each country has one too. Before I
quote 'loans to islands' I want to see how the three ways of counting compare."

## The question

For single and for shared starter loans, how many loans are there, how many are
flagged as an island on the loan itself, how many include at least one island country, and how
many cover island countries only?

## Why it matters

For a loan that covers several countries, "loans to islands" can be counted three
ways. The paragraph has to say which.

## What to hand back

One row per loan type (single, shared), five columns:

1. the loan type, as written in the data
2. the number of loans
3. the number of loans flagged as an island on the loan itself
4. the number of loans with at least one country that is an island according to the list of
   countries
5. the number of loans where every country on the loan is an island according to the list
   of countries

Every loan counts once, however many countries it covers. A loan with no country listed
counts in column 2 (and in column 3 if it is flagged), never in columns 4 or 5. A country
that is on a loan but not on the list of countries is not an island for columns 4 and 5.
Any order.

Write your query in `save/answers/025.sql`, then run `uv run play.py check`.
