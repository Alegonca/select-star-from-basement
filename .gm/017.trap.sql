-- Naive dedup: join back on each country's latest approval date. Countries with two loans on that day come back twice.
WITH single_country AS (
    SELECT c.CountryName, r.*
    FROM loans r
    JOIN loan_countries c USING (LoanID)
    WHERE r.Type = 'Single'
),
latest AS (
    SELECT CountryName, max(ApprovedOn) AS max_date, count(*) AS loans
    FROM single_country
    GROUP BY CountryName
)
SELECT s.CountryName, l.loans, substr(s.ApprovedOn, 1, 10), s.Status, s.AmountLent
FROM single_country s
JOIN latest l ON l.CountryName = s.CountryName AND l.max_date = s.ApprovedOn;
