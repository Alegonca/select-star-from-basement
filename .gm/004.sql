-- ordered
-- Trap: fan-out. A venture has one budget but one row for every country it reaches; joining and then summing counts the budget once per country.
WITH money AS (
    SELECT Trade, count(*) AS ventures, sum(HouseMoney) AS house_total
    FROM ventures
    GROUP BY Trade
),
reach AS (
    SELECT p.Trade, count(DISTINCT pc.CountryID) AS countries
    FROM ventures p
    JOIN venture_countries pc ON pc.VentureID = p.VentureID
    GROUP BY p.Trade
)
SELECT m.Trade, m.ventures, r.countries, m.house_total
FROM money m
JOIN reach r ON r.Trade = m.Trade
ORDER BY m.house_total DESC;
