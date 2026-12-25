-- Known-good alternative: real dates and CASE.
SELECT year(CAST(DueOn AS DATE)) AS y, count(*),
       count(CASE WHEN CAST(PaidOn AS DATE) < CAST(DueOn AS DATE) THEN 1 END),
       count(CASE WHEN CAST(PaidOn AS DATE) = CAST(DueOn AS DATE) THEN 1 END),
       count(CASE WHEN CAST(PaidOn AS DATE) > CAST(DueOn AS DATE) THEN 1 END),
       count(*) - count(PaidOn)
FROM payments GROUP BY 1 ORDER BY 1;
