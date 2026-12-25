-- ordered
-- Trap: COUNT vs COUNT DISTINCT. After joining countries to their ventures there is one row per country-venture pair, so a plain count gives pairs, not countries and not ventures; and an inner join leaves out every country that has no venture, and with it any region made up only of such countries.
SELECT
    c.Region,
    count(DISTINCT c.CountryID) AS countries,
    count(DISTINCT pc.CountryID) AS countries_with_ventures,
    count(DISTINCT pc.VentureID) AS ventures
FROM countries c
LEFT JOIN venture_countries pc ON pc.CountryID = c.CountryID
GROUP BY c.Region
ORDER BY countries DESC;
