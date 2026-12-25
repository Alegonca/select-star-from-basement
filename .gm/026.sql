-- unordered
-- Trap: a join used as a filter on a key that repeats. A firm has one row per venture in the venture-firm list, so joining loans to it to ask "does this partner have a venture?" repeats every loan once per venture of its partner. The question is an existence test (semi-join), not a join.
SELECT
    CASE WHEN EXISTS (SELECT 1 FROM venture_firms pe WHERE pe.FirmID = r.FirmID)
         THEN 'Both' ELSE 'Starter loans only' END AS grp,
    count(*) AS loans,
    count(DISTINCT r.FirmID) AS partners,
    sum(r.AmountLent) AS approved_money
FROM loans r
GROUP BY grp;
