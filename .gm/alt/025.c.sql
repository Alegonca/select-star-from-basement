-- Known-good alternative: three separate counts glued together by loan type, with bool_or and bool_and.
WITH flags AS (
    SELECT rc.LoanID,
           bool_or(coalesce(c.Island, 0) = 1) AS some_sids,
           bool_and(coalesce(c.Island, 0) = 1) AS only_sids
    FROM loan_countries rc
    LEFT JOIN countries c USING (CountryID)
    GROUP BY rc.LoanID
),
totals AS (
    SELECT Type, count(*) AS loans, count_if(CAST(Island AS INTEGER) = 1) AS flagged
    FROM loans
    GROUP BY Type
),
by_country AS (
    SELECT r.Type, count_if(f.some_sids) AS some_sids, count_if(f.only_sids) AS only_sids
    FROM loans r
    JOIN flags f ON f.LoanID = r.LoanID
    GROUP BY r.Type
)
SELECT t.Type, t.loans, t.flagged, coalesce(b.some_sids, 0), coalesce(b.only_sids, 0)
FROM totals t
LEFT JOIN by_country b ON b.Type = t.Type;
