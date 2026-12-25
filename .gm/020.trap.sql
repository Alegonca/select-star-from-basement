-- Naive: looks one level down only, and counts and sums over the per-venture tag rows.
SELECT
    pt.ParentTagID,
    count(DISTINCT pt.TagID) AS children,
    count(DISTINCT pt.TagID) AS descendants,
    count(*) AS ventures,
    sum(p.HouseMoney) AS house_total
FROM venture_tags pt
JOIN ventures p USING (VentureID)
WHERE pt.ParentTagID NOT IN (SELECT TagID FROM venture_tags)
GROUP BY pt.ParentTagID
ORDER BY ventures DESC, pt.ParentTagID;
