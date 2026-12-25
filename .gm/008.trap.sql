-- Naive: NOT IN against a list that contains NULLs is never true.
SELECT e.Type,
       count(*) AS firms,
       count(*) FILTER (WHERE e.FirmID NOT IN (SELECT FirmID FROM loans)) AS never_delivered
FROM firms e
GROUP BY e.Type;
