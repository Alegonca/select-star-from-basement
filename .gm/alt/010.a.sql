-- Known-good alternative: every firm id from either side, then two LEFT JOINs.
WITH d AS (
    SELECT FirmID, any_value(ShortName) AS acr, count(*) AS n, sum(HouseMoney) AS total
    FROM venture_firms JOIN ventures USING (VentureID)
    GROUP BY FirmID
),
ids AS (
    SELECT FirmID FROM firms
    UNION
    SELECT FirmID FROM d
)
SELECT coalesce(e.ShortName, d.acr) AS short_name,
       coalesce(e.Approved, 0), coalesce(d.n, 0),
       coalesce(e.HouseMoney, 0), coalesce(d.total, 0),
       coalesce(e.HouseMoney, 0) - coalesce(d.total, 0) AS gap
FROM ids
LEFT JOIN firms e ON e.FirmID = ids.FirmID
LEFT JOIN d ON d.FirmID = ids.FirmID
WHERE coalesce(e.Approved, 0) != coalesce(d.n, 0)
   OR coalesce(e.HouseMoney, 0) - coalesce(d.total, 0) > 1
   OR coalesce(d.total, 0) - coalesce(e.HouseMoney, 0) > 1
ORDER BY abs(gap) DESC, short_name;
