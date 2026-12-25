-- ordered
-- Trap: a missing score is not a 0 and a 0 is a real score, so neither COALESCE nor Score > 0 belongs here.
SELECT s.Floor, v.Trade, count(*) AS visits, count(x.Score) AS scored, round(avg(x.Score), 1) AS avg_score
FROM visits x
JOIN staff s ON s.StaffID = x.VisitorID
JOIN ventures v ON v.VentureID = x.VentureID
GROUP BY s.Floor, v.Trade
ORDER BY s.Floor, v.Trade;
