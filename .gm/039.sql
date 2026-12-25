-- ordered
-- Trap: a region's number of different ventures is not the sum of its subregions' numbers, since some ventures span several.
SELECT c.Region,
       CASE WHEN grouping(c.Subregion) = 1 THEN 'All' ELSE c.Subregion END AS subregion,
       count(DISTINCT c.CountryID) AS countries,
       count(DISTINCT pc.VentureID) AS ventures
FROM countries c
LEFT JOIN venture_countries pc ON pc.CountryID = c.CountryID
GROUP BY GROUPING SETS ((c.Region, c.Subregion), (c.Region))
ORDER BY c.Region, grouping(c.Subregion) DESC, c.Subregion;
