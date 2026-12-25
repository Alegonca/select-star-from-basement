-- Known-good alternative: the published side with what it can find, plus the firms only the venture list knows.
WITH d AS (
    SELECT pe.FirmID, pe.ShortName, count(*) AS n, sum(p.HouseMoney) AS total
    FROM venture_firms pe
    INNER JOIN ventures p ON p.VentureID = pe.VentureID
    GROUP BY pe.FirmID, pe.ShortName
),
sides AS (
    SELECT e.ShortName, coalesce(e.Approved, 0) AS pp, coalesce(d.n, 0) AS lp,
           coalesce(e.HouseMoney, 0) AS pu, coalesce(d.total, 0) AS lu
    FROM firms e
    LEFT JOIN d ON d.FirmID = e.FirmID
    UNION ALL
    SELECT d.ShortName, 0, d.n, 0, d.total
    FROM d
    WHERE NOT EXISTS (SELECT 1 FROM firms e WHERE e.FirmID = d.FirmID)
)
SELECT ShortName, pp, lp, pu, lu, pu - lu
FROM sides
WHERE pp <> lp OR abs(pu - lu) > 1
ORDER BY abs(pu - lu) DESC, ShortName;
