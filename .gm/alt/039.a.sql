-- Known-good alternative: two queries stacked.
SELECT Region, sub, n, p FROM (
    SELECT c.Region, 'All' AS sub, count(DISTINCT c.CountryID) AS n, count(DISTINCT pc.VentureID) AS p, 0 AS k
    FROM countries c LEFT JOIN venture_countries pc USING (CountryID) GROUP BY c.Region
    UNION ALL
    SELECT c.Region, c.Subregion, count(DISTINCT c.CountryID), count(DISTINCT pc.VentureID), 1
    FROM countries c LEFT JOIN venture_countries pc USING (CountryID) GROUP BY c.Region, c.Subregion)
ORDER BY Region, k, sub;
