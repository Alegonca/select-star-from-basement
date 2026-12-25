-- Known-good alternative: reach counted directly as distinct countries up to each year; the new ones are the difference.
WITH py AS (
    SELECT VentureID, year(MeetingDate::DATE) AS yr, HouseMoney AS total FROM ventures
),
yearly AS (
    SELECT yr, count(*) AS n, sum(total) AS total FROM py GROUP BY yr
),
reach AS (
    SELECT y.yr, count(DISTINCT pc.CountryID) AS c
    FROM yearly y
    LEFT JOIN py ON py.yr <= y.yr
    LEFT JOIN venture_countries pc ON pc.VentureID = py.VentureID
    GROUP BY y.yr
)
SELECT y.yr, y.n, y.total,
       (SELECT sum(z.total) FROM yearly z WHERE z.yr <= y.yr),
       r.c - coalesce(lag(r.c) OVER (ORDER BY y.yr), 0),
       r.c
FROM yearly y
JOIN reach r ON r.yr = y.yr
ORDER BY y.yr DESC;
