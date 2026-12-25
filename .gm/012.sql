-- ordered
-- Trap: gaps in the series. Years with no private food approvals have no rows, so LAG over the grouped rows compares against the last year that had approvals, not the previous calendar year (and the empty years vanish).
WITH years AS (
    SELECT unnest(range(1975, 1987)) AS yr
),
yearly AS (
    SELECT
        year(CAST(MeetingDate AS DATE)) AS yr,
        count(*) AS n,
        sum(HouseMoney) AS total
    FROM ventures
    WHERE Trade = 'Food' AND Ownership = 'Private'
    GROUP BY 1
),
filled AS (
    SELECT y.yr, coalesce(t.n, 0) AS n, coalesce(t.total, 0) AS total
    FROM years y
    LEFT JOIN yearly t USING (yr)
)
SELECT
    yr,
    n,
    total,
    total - lag(total) OVER (ORDER BY yr) AS change_money
FROM filled
ORDER BY yr DESC;
