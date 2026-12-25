-- Known-good alternative: subqueries instead of CTEs, CASE instead of coalesce, a named window.
SELECT y.yr, y.ventures, y.total,
       sum(y.total) OVER w,
       CASE WHEN d.nc IS NULL THEN 0 ELSE d.nc END,
       sum(CASE WHEN d.nc IS NULL THEN 0 ELSE d.nc END) OVER w
FROM (
    SELECT date_part('year', strptime(MeetingDate, '%Y-%m-%d')) AS yr, count(*) AS ventures, sum(HouseMoney) AS total
    FROM ventures
    GROUP BY 1
) y
LEFT JOIN (
    SELECT yr, count(*) AS nc
    FROM (
        SELECT pc.CountryID, min(date_part('year', strptime(p.MeetingDate, '%Y-%m-%d'))) AS yr
        FROM venture_countries pc
        INNER JOIN ventures p ON p.VentureID = pc.VentureID
        GROUP BY pc.CountryID
    )
    GROUP BY yr
) d ON d.yr = y.yr
WINDOW w AS (ORDER BY y.yr)
ORDER BY y.yr DESC;
