-- Shadows for 027. Where a proposed column is spotless, a slip in how it is tested shows nothing.
-- Each block gives one spotless column two pairs of loans that share a value; nothing else moves.
-- say: Your query would miscount the day a few loans share a Link. A spotless column forgives a slip in how it is tested.
UPDATE loans SET FileLink = (SELECT FileLink FROM loans WHERE LoanID = (SELECT LoanID FROM loans ORDER BY LoanID LIMIT 1 OFFSET 40)) WHERE LoanID = (SELECT LoanID FROM loans ORDER BY LoanID LIMIT 1 OFFSET 41);
UPDATE loans SET FileLink = (SELECT FileLink FROM loans WHERE LoanID = (SELECT LoanID FROM loans ORDER BY LoanID LIMIT 1 OFFSET 60)) WHERE LoanID = (SELECT LoanID FROM loans ORDER BY LoanID LIMIT 1 OFFSET 61);
-- say: Your query would miscount the day a few loans share a LoanID. A spotless column forgives a slip in how it is tested.
UPDATE loans SET LoanID = (SELECT LoanID FROM loans ORDER BY LoanID LIMIT 1 OFFSET 80) WHERE LoanID = (SELECT LoanID FROM loans ORDER BY LoanID LIMIT 1 OFFSET 81);
UPDATE loans SET LoanID = (SELECT LoanID FROM loans ORDER BY LoanID LIMIT 1 OFFSET 90) WHERE LoanID = (SELECT LoanID FROM loans ORDER BY LoanID LIMIT 1 OFFSET 91);
