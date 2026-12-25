-- unordered
-- Trap: the same flag lives at two grains (on the loan and on each of its countries), and the loan's own flag is neither "any country" nor "all countries" for shared loans. Joining loans to their countries and counting flags counts loan-country pairs; each loan has to be reduced to one row (any / all) first, and a loan with no country, or with a country that is not on the list, must survive the join.
-- The flags are cast because their encoding differs between copies of the records (true/false or 0/1).
WITH per_loan AS (
    SELECT
        r.LoanID,
        r.Type,
        CAST(r.Island AS INTEGER) AS flagged,
        coalesce(max(coalesce(CAST(c.Island AS INTEGER), 0)) FILTER (WHERE rc.LoanID IS NOT NULL), 0) AS any_island,
        coalesce(min(coalesce(CAST(c.Island AS INTEGER), 0)) FILTER (WHERE rc.LoanID IS NOT NULL), 0) AS all_islands
    FROM loans r
    LEFT JOIN loan_countries rc ON rc.LoanID = r.LoanID
    LEFT JOIN countries c ON c.CountryID = rc.CountryID
    GROUP BY r.LoanID, r.Type, CAST(r.Island AS INTEGER)
)
SELECT
    Type,
    count(*) AS loans,
    count(*) FILTER (WHERE flagged = 1) AS flagged_sids,
    sum(any_island) AS any_island,
    sum(all_islands) AS all_islands
FROM per_loan
GROUP BY Type;
