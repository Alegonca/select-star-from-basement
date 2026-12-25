-- ordered
-- Trap: Out for tea counted as agreement; <> instead of < gives each pair twice.
WITH cast_votes AS (
    SELECT b.VentureID, s.Name, b.Vote
    FROM votes b JOIN staff s ON s.StaffID = b.StaffID
    WHERE b.Vote IN ('For', 'Against')
)
SELECT a.Name AS one, b.Name AS other, count(*) AS shared, count(*) FILTER (WHERE a.Vote = b.Vote) AS agreed,
       round(100.0 * count(*) FILTER (WHERE a.Vote = b.Vote) / count(*), 1) AS pct
FROM cast_votes a
JOIN cast_votes b ON b.VentureID = a.VentureID AND a.Name < b.Name
GROUP BY a.Name, b.Name
HAVING count(*) >= 80
ORDER BY pct DESC, one, other;
