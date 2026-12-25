-- ordered
-- Trap: Reached is cumulative, so summing every year counts early progress several times; the latest form may be blank, so filter before ranking.
WITH latest AS (
    SELECT VentureID, Measure, Target, Reached
    FROM results
    WHERE Reached IS NOT NULL
    QUALIFY row_number() OVER (PARTITION BY VentureID, Measure ORDER BY Year DESC) = 1
)
SELECT Measure, count(*) AS ventures, sum(Reached) AS reached, sum(Target) AS target,
       round(100.0 * sum(Reached) / sum(Target), 1) AS pct
FROM latest
GROUP BY Measure
ORDER BY Measure;
