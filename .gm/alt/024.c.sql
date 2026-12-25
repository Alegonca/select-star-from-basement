-- Known-good alternative: the date test inside a second outer join, the cut-off written from the other side.
SELECT c.CountryName,
       count(pc.VentureID) AS all_time,
       count(recent.VentureID) AS since_1984
FROM countries c
LEFT JOIN venture_countries pc ON pc.CountryID = c.CountryID
LEFT JOIN ventures recent ON recent.VentureID = pc.VentureID AND recent.MeetingDate > '1983-12-31'
WHERE c.Island = 1
GROUP BY c.CountryID, c.CountryName
ORDER BY since_1984 DESC, all_time DESC, c.CountryName ASC;
