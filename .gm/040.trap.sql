-- Naive: the plain join loses the letters that match nothing.
SELECT v.Trade, count(*), count(DISTINCT v.VentureID), count(*) FILTER (WHERE l.AnsweredOn IS NULL)
FROM letters l JOIN ventures v ON v.VentureID = l.VentureID GROUP BY 1 ORDER BY 2 DESC;
