-- ordered
-- Trap: promises and renewals carry an amount but move no money; an inner join drops the ventures with no deals.
WITH handed AS (
    SELECT d.VentureID, sum(d.Amount) AS total
    FROM deals d
    JOIN mechanisms m ON m.MechanismID = d.MechanismID
    WHERE m.Kind <> 'Promising' AND d.RenewsID IS NULL
    GROUP BY d.VentureID
)
SELECT v.VentureRef,
       round(v.HouseMoney, 2) AS house_money,
       round(coalesce(h.total, 0), 2) AS handed_over,
       round(coalesce(h.total, 0) - v.HouseMoney, 2) AS difference
FROM ventures v
LEFT JOIN handed h ON h.VentureID = v.VentureID
WHERE abs(coalesce(h.total, 0) - v.HouseMoney) > 1
ORDER BY v.VentureRef;
