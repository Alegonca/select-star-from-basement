# Case 055: A promise is not a payment

*Level 1 · Analyst · 100 XP*

Thursday, 10:35. The Masked Accountant has put two ledgers on the mat and is waiting for one of them to give in.
"This one says what each venture was given. This one says how it was handed over," says the Accountant. "They should weigh the same. A
promise weighs nothing. A loan with a new name weighs nothing either, it is the old loan in a hat. Show me the ones that do not balance."

## The question

For which ventures does the money handed over through their deals not match the house money on their record, and by how
much?

## Why it matters

Each of these gets a letter. A letter to somebody whose books balance is an awkward letter.

## What to hand back

Money is handed over by a deal, with two exceptions. A deal of the kind Promising hands nothing over. A deal that renews an earlier one
hands nothing over either: it is the same money under a new name. A venture with no deals on file has been handed 0.

Only ventures where the two figures are more than one voltine apart. One row per venture, four columns:

1. the venture's approved reference (the LV or QV number)
2. the house money on its record
3. the money handed over through its deals
4. the difference: handed over minus house money, so that too little comes out below zero

Rounded to two decimal places. Sorted by reference.

Write your query in `save/answers/055.sql`, then run `uv run play.py check`.
