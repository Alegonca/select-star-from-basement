-- Naive: one first place each, ties or not.
WITH p AS (SELECT c.Name, v.Trade, count(*) AS n FROM letters l JOIN characters c ON c.CharacterID = l.WriterID JOIN ventures v ON v.VentureID = l.VentureID GROUP BY 1, 2),
q AS (SELECT *, row_number() OVER (PARTITION BY Name ORDER BY n DESC, Trade) AS k, sum(n) OVER (PARTITION BY Name) AS t FROM p)
SELECT Name, Trade, n, t FROM q WHERE k = 1 ORDER BY 1, 2;
