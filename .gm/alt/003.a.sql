-- Known-good alternative: real dates in a CTE, exclusive upper bounds.
WITH g AS (
    SELECT CAST(substr(ApprovedOn, 1, 10) AS DATE) AS a,
           CAST(substr(SentOn, 1, 10) AS DATE) AS s,
           AmountLent AS total
    FROM loans
)
SELECT CASE WHEN a < DATE '1980-01-01' THEN 'up to 1979' WHEN a < DATE '1984-01-01' THEN '1980 to 1983' ELSE '1984 onwards' END AS period,
       count(*), sum(total), round(avg(a - s), 1)
FROM g
GROUP BY 1
ORDER BY max(a) DESC;
