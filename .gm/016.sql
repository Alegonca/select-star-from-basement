-- ordered
-- Trap: the region name cannot be grouped on as published: one loan has no usable name (missing in one copy of the records, a fifth name in another), and some region codes are doubled up ('STAT, ST'); grouping by either column as it stands gives more than four rows.
WITH keyed AS (
    SELECT Status, Region, trim(split_part(RegionCode, ',', 1)) AS code
    FROM loans
),
region_names AS (
    -- code -> name: the name most loans with that code carry
    SELECT code, mode(Region) AS region_name
    FROM keyed
    GROUP BY code
)
SELECT
    n.region_name,
    count(*) AS loans,
    count(*) FILTER (WHERE k.Status IN ('Repaid', 'Closed')) AS finished,
    count(*) FILTER (WHERE k.Status = 'Paying Out') AS paying_out,
    count(*) FILTER (WHERE k.Status = 'Cancelled') AS cancelled,
    count(*) FILTER (WHERE k.Status NOT IN ('Repaid', 'Closed', 'Paying Out', 'Cancelled')) AS other_stage
FROM keyed k
JOIN region_names n ON n.code = k.code
GROUP BY n.region_name
ORDER BY loans DESC;
