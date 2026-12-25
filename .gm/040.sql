-- ordered
-- Trap: an inner join drops the letters with no venture and those naming an unknown one. Counting the ID on the letters side counts ventures that do not exist.
SELECT coalesce(v.Trade, 'Nobody we know') AS trade,
       count(*) AS letters,
       count(DISTINCT v.VentureID) AS ventures,
       count(*) FILTER (WHERE l.AnsweredOn IS NULL) AS unanswered
FROM letters l
LEFT JOIN ventures v ON v.VentureID = l.VentureID
GROUP BY 1
ORDER BY letters DESC;
