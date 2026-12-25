-- unordered
-- Trap: a country can have two loans approved on the same latest day, so "join back on the max date" (or rank) returns two rows for it; the tie has to be broken on the approved amount.
WITH single_country AS (
    SELECT
        c.CountryName,
        r.ApprovedOn,
        r.Status,
        r.AmountLent,
        count(*) OVER (PARTITION BY c.CountryID) AS loans,
        row_number() OVER (
            PARTITION BY c.CountryID
            ORDER BY r.ApprovedOn DESC, r.AmountLent DESC
        ) AS rn
    FROM loans r
    JOIN loan_countries c USING (LoanID)
    WHERE r.LoanID IN (
        SELECT LoanID FROM loan_countries GROUP BY LoanID HAVING count(*) = 1
    )
)
SELECT
    CountryName,
    loans,
    substr(ApprovedOn, 1, 10) AS latest_approved,
    Status,
    AmountLent
FROM single_country
WHERE rn = 1;
