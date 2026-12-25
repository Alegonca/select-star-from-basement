-- Known-good alternative: countries counted per loan first, then compared: Island countries against all countries listed.
WITH per_loan AS (
    SELECT rc.LoanID,
           count(*) AS n_countries,
           count(*) FILTER (WHERE c.Island = 1) AS n_sids
    FROM loan_countries rc
    LEFT JOIN countries c ON c.CountryID = rc.CountryID
    GROUP BY rc.LoanID
)
SELECT r.Type,
       count(*) AS loans,
       sum(CASE WHEN CAST(r.Island AS INTEGER) = 1 THEN 1 ELSE 0 END) AS flagged,
       sum(CASE WHEN g.n_sids >= 1 THEN 1 ELSE 0 END) AS any_sids,
       sum(CASE WHEN g.n_sids = g.n_countries THEN 1 ELSE 0 END) AS all_sids
FROM loans r
LEFT JOIN per_loan g ON g.LoanID = r.LoanID
GROUP BY r.Type;
