-- Known-good alternative: first appearances by row_number, the two country columns by correlated subquery.
WITH py AS (
    SELECT VentureID, CAST(substr(MeetingDate, 1, 4) AS INTEGER) AS yr, HouseMoney AS total FROM ventures
),
yearly AS (
    SELECT yr, count(*) AS n, sum(total) AS total FROM py GROUP BY yr
),
firsts AS (
    SELECT CountryID, yr
    FROM (
        SELECT pc.CountryID, py.yr,
               row_number() OVER (PARTITION BY pc.CountryID ORDER BY py.yr) AS rn
        FROM venture_countries pc
        JOIN py ON py.VentureID = pc.VentureID
    )
    WHERE rn = 1
)
SELECT y.yr, y.n, y.total,
       sum(y.total) OVER (ORDER BY y.yr ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
       (SELECT count(*) FROM firsts f WHERE f.yr = y.yr),
       (SELECT count(*) FROM firsts f WHERE f.yr <= y.yr)
FROM yearly y
ORDER BY y.yr DESC;
