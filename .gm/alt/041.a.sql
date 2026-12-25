WITH cards AS (SELECT x.Score, s.Floor, x.VentureID FROM visits x, staff s WHERE x.VisitorID = s.StaffID)
SELECT Floor, Trade, count(*), sum(CASE WHEN Score IS NOT NULL THEN 1 ELSE 0 END), round(1.0 * sum(Score) / count(Score), 1)
FROM cards JOIN ventures USING (VentureID) GROUP BY Floor, Trade ORDER BY 1, 2;
