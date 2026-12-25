-- Naive: a forgotten score becomes a 0.
SELECT s.Floor, v.Trade, count(*), count(x.Score), round(avg(coalesce(x.Score, 0)), 1)
FROM visits x JOIN staff s ON s.StaffID = x.VisitorID JOIN ventures v ON v.VentureID = x.VentureID
GROUP BY 1, 2 ORDER BY 1, 2;
