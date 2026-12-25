-- Known-good alternative: arg_max picks the figure of the latest year.
SELECT Measure, count(*), sum(r), sum(t), round(sum(r) * 100.0 / sum(t), 1)
FROM (SELECT Measure, VentureID, arg_max(Reached, Year) AS r, arg_max(Target, Year) AS t FROM results WHERE Reached IS NOT NULL GROUP BY 1, 2)
GROUP BY Measure ORDER BY Measure;
