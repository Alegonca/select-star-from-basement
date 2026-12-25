-- ordered
-- Traps: (1) rows with no partner: some firms that run ventures are not on the firm list, so an inner join (or a LEFT JOIN that starts from the firm list) silently drops their ventures. (2) ratio of sums, not the average of per-venture ratios.
SELECT
    coalesce(e.Type, 'Not listed') AS entity_type,
    count(DISTINCT pe.FirmID) AS firms,
    count(*) AS ventures,
    sum(p.HouseMoney) AS house_total,
    round(sum(p.OutsideMoney) / sum(p.HouseMoney), 2) AS outside_per_house
FROM ventures p
JOIN venture_firms pe ON pe.VentureID = p.VentureID
LEFT JOIN firms e ON e.FirmID = pe.FirmID
GROUP BY entity_type
ORDER BY ventures DESC;
