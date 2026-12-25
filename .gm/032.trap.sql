-- Naive: LIKE takes capitals seriously, so a loan whose title has the words in lower case is left off the pull list.
SELECT LoanID, LoanTitle, AmountLent
FROM loans
WHERE Status = 'Paying Out'
  AND LoanTitle LIKE '%Grand Opening%';
