-- Known-good alternative: the region read off the start of the code.
WITH r AS (
    SELECT Status,
           CASE WHEN RegionCode LIKE 'NEON%' THEN 'Neon Strand'
                WHEN RegionCode LIKE 'STAT%' THEN 'Static Sea'
                WHEN RegionCode LIKE 'VECT%' THEN 'Vector Alps'
                WHEN RegionCode LIKE 'CHRM%' THEN 'Chrome Belt'
           END AS region
    FROM loans
)
SELECT region,
       count(*) AS loans,
       sum(CASE WHEN Status = 'Repaid' OR Status = 'Closed' THEN 1 ELSE 0 END),
       sum(CASE WHEN Status = 'Paying Out' THEN 1 ELSE 0 END),
       sum(CASE WHEN Status = 'Cancelled' THEN 1 ELSE 0 END),
       sum(CASE WHEN Status IN ('Repaid', 'Closed', 'Paying Out', 'Cancelled') THEN 0 ELSE 1 END)
FROM r
GROUP BY region
ORDER BY loans DESC;
