-- Naive: the date filter in WHERE discards the NULL rows the LEFT JOIN had kept, and the older ventures with them.
SELECT c.CountryName, count(p.VentureID), count(p.VentureID)
FROM countries c
LEFT JOIN venture_countries pc ON pc.CountryID = c.CountryID
LEFT JOIN ventures p ON p.VentureID = pc.VentureID
WHERE c.Island = 1 AND p.MeetingDate >= '1984-01-01'
GROUP BY c.CountryID, c.CountryName
ORDER BY 3 DESC, 2 DESC, 1;
