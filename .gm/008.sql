-- unordered
-- Trap: anti-join with NULLs. Some starter loans have no FirmID, so "NOT IN (SELECT FirmID FROM loans)" is never true and returns nobody.
SELECT
    e.Type,
    count(*) AS firms,
    count(*) FILTER (
        WHERE NOT EXISTS (SELECT 1 FROM loans r WHERE r.FirmID = e.FirmID)
    ) AS never_delivered
FROM firms e
GROUP BY e.Type;
