-- Naive: tea counts as a vote.
WITH c AS (SELECT VentureID, Name, Vote FROM votes JOIN staff USING (StaffID))
SELECT a.Name, b.Name, count(*), count(*) FILTER (WHERE a.Vote = b.Vote), round(100.0 * count(*) FILTER (WHERE a.Vote = b.Vote) / count(*), 1) AS pct
FROM c a JOIN c b ON b.VentureID = a.VentureID AND a.Name < b.Name GROUP BY 1, 2 HAVING count(*) >= 80 ORDER BY pct DESC, 1, 2;
