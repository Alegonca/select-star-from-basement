-- ordered
-- Trap: chasm (two unrelated one-to-many sets joined through the same key). Joining a region's ventures and its starter loans in one query pairs every venture with every loan; DISTINCT rescues the counts, the sums explode.
WITH pj AS (
    SELECT pr.Name AS region, count(*) AS ventures, sum(p.HouseMoney) AS house_total
    FROM venture_regions pr
    JOIN ventures p ON p.VentureID = pr.VentureID
    GROUP BY pr.Name
),
rd AS (
    SELECT Region AS region, count(*) AS loans, sum(AmountLent) AS loan_money
    FROM loans
    GROUP BY Region
)
SELECT pj.region, pj.ventures, pj.house_total, rd.loans, rd.loan_money
FROM pj
JOIN rd ON rd.region = pj.region
ORDER BY pj.house_total DESC;
