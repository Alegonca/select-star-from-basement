-- ordered
-- Trap: a visit must match firm AND country; matching the country alone, or counting visits instead of distinct countries, hands out plaques too freely.
WITH reach AS (
    SELECT DISTINCT vf.ShortName, vc.CountryID
    FROM venture_firms vf JOIN venture_countries vc ON vc.VentureID = vf.VentureID
), seen AS (
    SELECT vf.ShortName, x.CountryID, min(x.VisitedOn) AS first_day, count(*) AS visits
    FROM visits x JOIN venture_firms vf ON vf.VentureID = x.VentureID
    GROUP BY vf.ShortName, x.CountryID
)
SELECT r.ShortName, count(*) AS countries, sum(s.visits) AS visits, max(s.first_day) AS completed
FROM reach r
LEFT JOIN seen s ON s.ShortName = r.ShortName AND s.CountryID = r.CountryID
GROUP BY r.ShortName
HAVING count(*) >= 2 AND count(s.CountryID) = count(*)
ORDER BY countries DESC, r.ShortName;
