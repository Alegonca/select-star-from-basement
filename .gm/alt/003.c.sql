-- Known-good alternative: one SELECT per period, stacked, by calendar year.
WITH g AS (
    SELECT year(CAST(ApprovedOn AS TIMESTAMP)) AS y,
           AmountLent AS total,
           date_diff('day', CAST(SentOn AS TIMESTAMP), CAST(ApprovedOn AS TIMESTAMP)) AS days
    FROM loans
),
stacked AS (
    SELECT 3 AS pos, 'up to 1979' AS period, count(*) AS n, sum(total) AS total, avg(days) AS d FROM g WHERE y <= 1979
    UNION ALL
    SELECT 2, '1980 to 1983', count(*), sum(total), avg(days) FROM g WHERE y BETWEEN 1980 AND 1983
    UNION ALL
    SELECT 1, '1984 onwards', count(*), sum(total), avg(days) FROM g WHERE y >= 1984
)
SELECT period, n, total, round(d, 1) FROM stacked ORDER BY pos;
