-- ordered
-- Trap: cups belong to a meeting, ventures and votes are finer grains. Joining first repeats the cups. Two meetings approved nothing and still drank tea.
WITH approved AS (
    SELECT Meeting, count(*) AS n FROM ventures GROUP BY Meeting
), against AS (
    SELECT v.Meeting, count(*) AS n
    FROM votes b JOIN ventures v ON v.VentureID = b.VentureID
    WHERE b.Vote = 'Against'
    GROUP BY v.Meeting
)
SELECT CAST(substr(m.HeldOn, 1, 4) AS INTEGER) AS yr, count(*) AS meetings, sum(m.CupsServed) AS cups,
       coalesce(sum(a.n), 0) AS ventures, coalesce(sum(g.n), 0) AS against
FROM meetings m
LEFT JOIN approved a ON a.Meeting = m.Meeting
LEFT JOIN against g ON g.Meeting = m.Meeting
GROUP BY yr
ORDER BY yr;
