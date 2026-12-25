-- Naive: inner join to the firm list (the ventures of firms that are not on it drop out) and an average of per-venture ratios.
SELECT
    e.Type AS entity_type,
    count(DISTINCT e.FirmID) AS firms,
    count(*) AS ventures,
    sum(p.HouseMoney) AS house_total,
    round(avg(p.OutsideMoney / p.HouseMoney), 2) AS outside_per_house
FROM ventures p
JOIN venture_firms pe ON pe.VentureID = p.VentureID
JOIN firms e ON e.FirmID = pe.FirmID
GROUP BY e.Type
ORDER BY ventures DESC;
