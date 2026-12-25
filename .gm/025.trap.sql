-- Naive: join everything and count. Each loan is repeated once per country, the flags are counted per pair, and a loan with no country on the list is lost.
SELECT r.Type,
       count(*),
       sum(CAST(r.Island AS INTEGER)),
       sum(c.Island),
       sum(CASE WHEN CAST(r.Island AS INTEGER) = 1 AND c.Island = 1 THEN 1 ELSE 0 END)
FROM loans r
JOIN loan_countries rc ON rc.LoanID = r.LoanID
JOIN countries c ON c.CountryID = rc.CountryID
GROUP BY r.Type;
