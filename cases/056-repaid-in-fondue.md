# Case 056: Repaid in fondue

*Level 2 · Senior Analyst · 100 XP*

Friday, 12:20, the canteen. Roxanne Rollerink comes past the cashier's desk, and then past it again. "They have
brought the money back," calls Roxanne, on the way through. "It is in pots." The cashier looks at the fondue, the
toasters, and a man who has begun to clap. "I need all this in voltines," says the cashier, "and I need to know if it is enough."

## The question

For each way of lending money, how much was due back by the end of 1986, and how much of that has come back?

## Why it matters

Everything came back in whatever the deal said it would come back in. A pot is not a voltine, and a wheelbarrow of sparks
looks like a great deal of money until somebody counts it.

## What to hand back

Only mechanisms of the kind Lending, and only deals with a due date up to and including 1986-12-31. Each deal stands on its own, renewed or not.

- What is due on a deal is its amount, plus simple interest: the amount times the yearly rate times the mechanism's number of years. The rate is written in percent. Where nobody agreed a rate, there is no interest.
- What came back is the quantity of each repayment times what one of them is worth in voltines. Where nobody has set a worth, it is worth 0.

One row per mechanism with at least one such deal, five columns:

1. the name of the mechanism
2. the number of those deals
3. what was due, in millions of voltines, to one decimal place
4. what came back, in millions of voltines, to one decimal place
5. what came back as a percentage of what was due, to one decimal place

Highest percentage first; where two are level, by name.

Write your query in `save/answers/056.sql`, then run `uv run play.py check`.
