# Case 040: Dear Sir or Madam

*Level 0 · Desk Officer · 100 XP*

Monday, 10:10. The post room clerk wheels in a sack and leans on it. Dolores Fax is with it, looking sorry for
everybody. "Customers write to us about the ventures," says the clerk. "Some thank us. Some want their umbrella. Some do not say which venture they mean, and one
or two mean something we never paid for. Before I sort them, how many of each?"

## The question

For the letters about ventures in each trade, how many letters are there, how many different
ventures are they about, and how many letters have had no answer yet?

## Why it matters

The clerk will count the sack. If the lines do not add up to every letter in it, the clerk
will bring it back.

## What to hand back

One row per trade, and one more for the letters that cannot be matched to a venture. Four columns:

1. the trade, or `Nobody we know` for a letter that names no venture, or names one that is not among our ventures
2. the number of letters
3. the number of different ventures of ours those letters are about (0 on the `Nobody we know` line)
4. the number of letters with no answer date

Every letter counts once. Most letters first.

Write your query in `save/answers/040.sql`, then run `uv run play.py check`.
