-- Naive: join everything, then add up.
SELECT CAST(substr(m.HeldOn, 1, 4) AS INTEGER) AS yr, count(DISTINCT m.Meeting), sum(m.CupsServed), count(DISTINCT v.VentureID), count(*) FILTER (WHERE b.Vote = 'Against')
FROM meetings m LEFT JOIN ventures v ON v.Meeting = m.Meeting LEFT JOIN votes b ON b.VentureID = v.VentureID
GROUP BY yr ORDER BY yr;
