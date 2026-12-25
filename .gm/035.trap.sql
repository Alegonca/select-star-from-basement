-- Naive: sorts by the name and counts rows after the join.
SELECT c.IncomeGroup, count(*), count(pc.CountryID), count(DISTINCT pc.VentureID)
FROM countries c LEFT JOIN venture_countries pc ON pc.CountryID = c.CountryID
GROUP BY c.IncomeGroup ORDER BY c.IncomeGroup;
