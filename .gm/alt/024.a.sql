-- Known-good alternative: two correlated subqueries, no outer join at all.
SELECT c.CountryName,
       (SELECT count(*) FROM venture_countries pc WHERE pc.CountryID = c.CountryID) AS all_time,
       (SELECT count(*)
        FROM venture_countries pc
        JOIN ventures p ON p.VentureID = pc.VentureID
        WHERE pc.CountryID = c.CountryID AND CAST(p.MeetingDate AS DATE) >= DATE '1984-01-01') AS since_1984
FROM countries c
WHERE c.Island = 1
ORDER BY since_1984 DESC, all_time DESC, c.CountryName;
