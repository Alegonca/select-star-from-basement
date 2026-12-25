-- Known-good alternative: FULL JOIN in a subquery, CASE and ifnull for the missing side, the test turned inside out.
SELECT *
FROM (
    SELECT CASE WHEN e.ShortName IS NULL THEN d.ShortName ELSE e.ShortName END AS short_name,
           CASE WHEN e.Approved IS NULL THEN 0 ELSE e.Approved END AS pp,
           ifnull(d.n, 0) AS lp,
           ifnull(e.HouseMoney, 0) AS pu,
           ifnull(d.total, 0) AS lu,
           ifnull(e.HouseMoney, 0) - ifnull(d.total, 0) AS gap
    FROM firms e
    FULL OUTER JOIN (
        SELECT pe.FirmID, pe.ShortName, count(p.VentureID) AS n, sum(p.HouseMoney) AS total
        FROM ventures p, venture_firms pe
        WHERE p.VentureID = pe.VentureID
        GROUP BY pe.FirmID, pe.ShortName
    ) d ON e.FirmID = d.FirmID
) t
WHERE NOT (pp = lp AND abs(gap) <= 1)
ORDER BY abs(gap) DESC, short_name;
