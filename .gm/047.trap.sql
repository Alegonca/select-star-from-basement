-- Naive: any visit to the country will do.
WITH reach AS (SELECT DISTINCT ShortName, CountryID FROM venture_firms JOIN venture_countries USING (VentureID)),
seen AS (SELECT CountryID, min(VisitedOn) AS d, count(*) AS n FROM visits GROUP BY 1)
SELECT ShortName, count(*), sum(n), max(d) FROM reach LEFT JOIN seen USING (CountryID) GROUP BY 1
HAVING count(*) >= 2 AND count(d) = count(*) ORDER BY 2 DESC, 1;
