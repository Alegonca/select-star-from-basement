-- Naive: counts rows of the join. Countries are counted once per venture, ventures once per country.
SELECT
    c.Region,
    count(c.CountryID) AS countries,
    count(pc.CountryID) AS countries_with_ventures,
    count(pc.VentureID) AS ventures
FROM countries c
LEFT JOIN venture_countries pc ON pc.CountryID = c.CountryID
GROUP BY c.Region
ORDER BY countries DESC;
