SELECT CASE WHEN v.VentureID IS NULL THEN 'Nobody we know' ELSE v.Trade END, count(l.LetterID), count(DISTINCT v.VentureID), sum(CASE WHEN l.AnsweredOn IS NULL THEN 1 ELSE 0 END)
FROM ventures v RIGHT JOIN letters l ON l.VentureID = v.VentureID GROUP BY 1 ORDER BY 2 DESC;
