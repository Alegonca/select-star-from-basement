-- Shadows for 025. Two edges the case pins that a copy of the records may hold no row for.
-- say: Your query would miscount a loan that lists no country at all.
DELETE FROM loan_countries WHERE LoanID = (SELECT g.LoanID FROM loans g JOIN loan_countries gc ON gc.LoanID = g.LoanID JOIN countries c ON c.CountryID = gc.CountryID WHERE NOT g.Island AND NOT c.Island AND g.Type = 'Single' GROUP BY g.LoanID HAVING count(*) = 1 ORDER BY g.LoanID LIMIT 1 OFFSET 0);
-- say: Your query would count a loan as islands only although one of its countries is not on the list of countries.
UPDATE loan_countries SET CountryID = -1 WHERE LoanID = (SELECT gc.LoanID FROM loan_countries gc JOIN countries c ON c.CountryID = gc.CountryID WHERE c.Island GROUP BY gc.LoanID HAVING count(*) = 1 ORDER BY gc.LoanID LIMIT 1);
