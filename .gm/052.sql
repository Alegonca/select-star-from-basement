-- ordered
-- Trap: ROW_NUMBER (or arg_max) silently picks one of two tied trades; the totals must count only letters about ventures of ours.
WITH piles AS (
    SELECT c.Name, v.Trade, count(*) AS n
    FROM letters l
    JOIN characters c ON c.CharacterID = l.WriterID
    JOIN ventures v ON v.VentureID = l.VentureID
    GROUP BY c.Name, v.Trade
), placed AS (
    SELECT *, rank() OVER (PARTITION BY Name ORDER BY n DESC) AS place, sum(n) OVER (PARTITION BY Name) AS total
    FROM piles
)
SELECT Name, Trade, n, total
FROM placed
WHERE place = 1
ORDER BY Name, Trade;
