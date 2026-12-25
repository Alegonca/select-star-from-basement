-- unordered
-- Trap: text is compared letter for letter. An exact match on the title finds only the loans whose title is those two words and nothing else, and a case-sensitive LIKE '%Grand Opening%' misses the titles typed with other capitals; only a pattern that ignores capitals finds them all.
SELECT LoanID, LoanTitle, AmountLent
FROM loans
WHERE Status = 'Paying Out'
  AND LoanTitle ILIKE '%grand opening%';
