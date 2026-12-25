SELECT least(s.Name, t.Name) x, greatest(s.Name, t.Name) y, count(*), sum(CASE WHEN a.Vote = b.Vote THEN 1 ELSE 0 END), round(avg(CASE WHEN a.Vote = b.Vote THEN 100.0 ELSE 0 END), 1) p
FROM votes a JOIN votes b ON a.VentureID = b.VentureID AND a.StaffID < b.StaffID JOIN staff s ON s.StaffID = a.StaffID JOIN staff t ON t.StaffID = b.StaffID
WHERE a.Vote <> 'Out for tea' AND b.Vote <> 'Out for tea' GROUP BY 1, 2 HAVING count(*) > 79 ORDER BY p DESC, x, y;
