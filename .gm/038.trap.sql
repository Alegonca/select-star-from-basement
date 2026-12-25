-- Naive: whatever was not early or on the day must be late.
SELECT CAST(substr(DueOn, 1, 4) AS INTEGER) AS yr, count(*),
       sum(CASE WHEN PaidOn < DueOn THEN 1 ELSE 0 END), sum(CASE WHEN PaidOn = DueOn THEN 1 ELSE 0 END),
       sum(CASE WHEN PaidOn < DueOn THEN 0 WHEN PaidOn = DueOn THEN 0 ELSE 1 END), count(*) FILTER (WHERE PaidOn IS NULL)
FROM payments GROUP BY yr ORDER BY yr;
