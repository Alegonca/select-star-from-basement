WITH pairs AS (SELECT DISTINCT f.ShortName, c.CountryID FROM venture_firms f JOIN venture_countries c USING (VentureID)),
went AS (SELECT f.ShortName, x.CountryID, x.VisitedOn FROM visits x JOIN venture_firms f USING (VentureID)),
firsts AS (SELECT ShortName, CountryID, min(VisitedOn) d FROM went GROUP BY 1, 2)
SELECT p.ShortName, count(*), (SELECT count(*) FROM went w WHERE w.ShortName = p.ShortName), (SELECT max(d) FROM firsts z WHERE z.ShortName = p.ShortName)
FROM pairs p WHERE NOT EXISTS (SELECT 1 FROM pairs q WHERE q.ShortName = p.ShortName AND NOT EXISTS (SELECT 1 FROM went w WHERE w.ShortName = q.ShortName AND w.CountryID = q.CountryID))
GROUP BY 1 HAVING count(*) > 1 ORDER BY 2 DESC, 1;
