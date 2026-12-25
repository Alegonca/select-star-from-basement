-- unordered
-- Trap: ratio of sums vs average of ratios. Averaging each venture's own outside money ratio lets small ventures weigh as much as huge ones and gives a very different answer.
WITH spread AS (
    SELECT VentureID, count(*) AS n_countries
    FROM venture_countries
    GROUP BY VentureID
)
SELECT
    CASE WHEN s.n_countries = 1 THEN '1'
         WHEN s.n_countries <= 5 THEN '2-5'
         ELSE '6+' END AS countries_covered,
    count(*) AS ventures,
    sum(p.HouseMoney) AS house_total,
    round(sum(p.OutsideMoney) / sum(p.HouseMoney), 2) AS outside_per_house
FROM ventures p
JOIN spread s ON s.VentureID = p.VentureID
GROUP BY 1;
