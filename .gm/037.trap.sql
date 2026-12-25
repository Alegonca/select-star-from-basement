-- Naive: adds up every form.
SELECT Measure, count(DISTINCT VentureID), sum(Reached), sum(Target), round(100.0 * sum(Reached) / sum(Target), 1)
FROM results GROUP BY Measure ORDER BY Measure;
