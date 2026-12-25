-- ordered
-- Traps: (1) rows with no partner on either side: some firms run ventures but are not in the firms table, and some have published totals but no ventures, so neither LEFT nor INNER is enough; (2) NULL vs zero: a missing side is NULL, and NULL <> x is never true, so those rows vanish unless NULL becomes 0.
WITH derived AS (
    SELECT pe.FirmID, pe.ShortName, count(*) AS n, sum(p.HouseMoney) AS total
    FROM venture_firms pe
    JOIN ventures p ON p.VentureID = pe.VentureID
    GROUP BY pe.FirmID, pe.ShortName
)
SELECT
    coalesce(e.ShortName, d.ShortName) AS short_name,
    coalesce(e.Approved, 0) AS published_ventures,
    coalesce(d.n, 0) AS listed_ventures,
    coalesce(e.HouseMoney, 0) AS published_money,
    coalesce(d.total, 0) AS listed_money,
    coalesce(e.HouseMoney, 0) - coalesce(d.total, 0) AS gap_money
FROM firms e
FULL JOIN derived d ON d.FirmID = e.FirmID
WHERE coalesce(e.Approved, 0) <> coalesce(d.n, 0)
   OR abs(coalesce(e.HouseMoney, 0) - coalesce(d.total, 0)) > 1
ORDER BY abs(gap_money) DESC, short_name;
