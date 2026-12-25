WITH p AS (SELECT c.Name, v.Trade, count(*) AS n FROM ventures v JOIN letters l USING (VentureID) JOIN characters c ON c.CharacterID = l.WriterID GROUP BY 1, 2),
m AS (SELECT Name, max(n) AS top, sum(n) AS total FROM p GROUP BY 1)
SELECT p.Name, p.Trade, p.n, m.total FROM p JOIN m ON m.Name = p.Name AND m.top = p.n ORDER BY p.Name, p.Trade;
