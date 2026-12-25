-- Known-good alternative: counted per country first, then LEFT JOINed and filled with 0.
WITH per_country AS (
    SELECT pc.CountryID,
           count(*) AS n,
           sum(CASE WHEN year(p.MeetingDate::DATE) >= 1984 THEN 1 ELSE 0 END) AS recent
    FROM venture_countries pc
    INNER JOIN ventures p USING (VentureID)
    GROUP BY pc.CountryID
)
SELECT c.CountryName, coalesce(k.n, 0), coalesce(k.recent, 0)
FROM countries c
LEFT JOIN per_country k ON k.CountryID = c.CountryID
WHERE c.Island = 1
ORDER BY 3 DESC, 2 DESC, 1;
