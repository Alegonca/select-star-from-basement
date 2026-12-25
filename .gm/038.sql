-- ordered
-- Trap: subtracting, or an ELSE, files the instalments with no payment date under "after".
SELECT CAST(substr(DueOn, 1, 4) AS INTEGER) AS yr,
       count(*) AS due,
       count(*) FILTER (WHERE PaidOn < DueOn) AS before_date,
       count(*) FILTER (WHERE PaidOn = DueOn) AS on_date,
       count(*) FILTER (WHERE PaidOn > DueOn) AS after_date,
       count(*) FILTER (WHERE PaidOn IS NULL) AS waiting
FROM payments
GROUP BY yr
ORDER BY yr;
