-- Known-good alternative: a small table of rungs, and each count in a subquery.
WITH rungs(n, name) AS (VALUES (1, 'One light'), (2, 'Two lights'), (3, 'Three lights'), (4, 'Four lights')),
c AS (SELECT CountryID, IncomeGroup AS name FROM countries)
SELECT r.name,
       (SELECT count(*) FROM c WHERE c.name = r.name),
       (SELECT count(*) FROM c WHERE c.name = r.name AND EXISTS (SELECT 1 FROM venture_countries pc WHERE pc.CountryID = c.CountryID)),
       (SELECT count(DISTINCT pc.VentureID) FROM c JOIN venture_countries pc ON pc.CountryID = c.CountryID WHERE c.name = r.name)
FROM rungs r WHERE EXISTS (SELECT 1 FROM c WHERE c.name = r.name) ORDER BY r.n;
