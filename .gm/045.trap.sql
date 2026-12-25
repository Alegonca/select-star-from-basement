-- Naive: every price that began before the meeting.
SELECT CAST(substr(m.HeldOn, 1, 4) AS INTEGER) AS yr, count(DISTINCT m.Meeting), sum(m.CupsServed), round(sum(m.CupsServed * p.SparksPerCup) / 100.0, 2)
FROM meetings m JOIN tea_prices p ON p.PricedFrom <= m.HeldOn GROUP BY yr ORDER BY yr;
