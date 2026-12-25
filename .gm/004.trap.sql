-- Naive: one join, then aggregate. The distinct counts survive; the money is multiplied.
SELECT
    p.Trade,
    count(DISTINCT p.VentureID) AS ventures,
    count(DISTINCT pc.CountryID) AS countries,
    sum(p.HouseMoney) AS house_total
FROM ventures p
JOIN venture_countries pc ON pc.VentureID = p.VentureID
GROUP BY p.Trade
ORDER BY house_total DESC;
