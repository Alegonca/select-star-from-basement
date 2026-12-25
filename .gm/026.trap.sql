-- Naive: the join answers "has a venture?" but repeats each loan once per venture of its partner.
SELECT CASE WHEN pe.FirmID IS NOT NULL THEN 'Both' ELSE 'Starter loans only' END AS grp,
       count(*),
       count(DISTINCT r.FirmID),
       sum(r.AmountLent)
FROM loans r
LEFT JOIN venture_firms pe ON pe.FirmID = r.FirmID
GROUP BY grp;
