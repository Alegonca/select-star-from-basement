-- ordered
-- Trap: the groups have an order that their spelling does not have, and the join to ventures repeats each country once per venture.
SELECT c.IncomeGroup AS income_group,
       count(DISTINCT c.CountryID) AS countries,
       count(DISTINCT pc.CountryID) AS reached,
       count(DISTINCT pc.VentureID) AS ventures
FROM countries c
LEFT JOIN venture_countries pc ON pc.CountryID = c.CountryID
GROUP BY c.IncomeGroup
ORDER BY CASE c.IncomeGroup WHEN 'One light' THEN 1 WHEN 'Two lights' THEN 2 WHEN 'Three lights' THEN 3 ELSE 4 END;
