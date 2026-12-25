-- ordered
-- Trap: summing HouseMoney after joining the deals repeats it per deal; counting deals instead of different mechanisms.
WITH ways AS (
    SELECT VentureID, count(DISTINCT MechanismID) AS n
    FROM deals
    GROUP BY VentureID
)
SELECT v.Trade,
       count(*) AS ventures,
       count(*) FILTER (WHERE w.n > 1) AS nervous,
       coalesce(sum(v.HouseMoney) FILTER (WHERE w.n > 1), 0) AS house_money
FROM ventures v
LEFT JOIN ways w ON w.VentureID = v.VentureID
GROUP BY v.Trade
ORDER BY v.Trade;
