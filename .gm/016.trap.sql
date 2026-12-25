-- Naive pivot: groups by the region name as published, so the loan without a usable region name becomes a fifth row.
SELECT
    Region,
    count(*) AS loans,
    sum(CASE WHEN Status IN ('Repaid', 'Closed') THEN 1 ELSE 0 END) AS finished,
    sum(CASE WHEN Status = 'Paying Out' THEN 1 ELSE 0 END) AS paying_out,
    sum(CASE WHEN Status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled,
    sum(CASE WHEN Status NOT IN ('Repaid', 'Closed', 'Paying Out', 'Cancelled') THEN 1 ELSE 0 END) AS other_stage
FROM loans
GROUP BY Region
ORDER BY loans DESC;
