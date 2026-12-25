-- Naive: adds up the subregions.
WITH s AS (SELECT c.Region, c.Subregion, count(DISTINCT c.CountryID) AS n, count(DISTINCT pc.VentureID) AS p
           FROM countries c LEFT JOIN venture_countries pc ON pc.CountryID = c.CountryID GROUP BY ALL)
SELECT Region, sub, n, p FROM (
    SELECT Region, 'All' AS sub, sum(n) AS n, sum(p) AS p, 0 AS k FROM s GROUP BY Region
    UNION ALL SELECT Region, Subregion, n, p, 1 FROM s)
ORDER BY Region, k, sub;
