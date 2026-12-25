-- Known-good alternative: the name borrowed from the other loans that start with the same code.
WITH r AS (
    SELECT Status,
           mode(Region) OVER (PARTITION BY split_part(RegionCode, ',', 1)) AS region
    FROM loans
)
SELECT region,
       count(*) AS loans,
       count(*) FILTER (WHERE Status IN ('Repaid', 'Closed')),
       count(*) FILTER (WHERE Status = 'Paying Out'),
       count(*) FILTER (WHERE Status = 'Cancelled'),
       count(*) FILTER (WHERE Status NOT IN ('Repaid', 'Closed', 'Paying Out', 'Cancelled'))
FROM r
GROUP BY region
ORDER BY loans DESC;
