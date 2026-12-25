-- ordered
-- Trap: zero is a placeholder, not a finding. AVG skips NULLs but happily averages the zeros; and filtering them out in WHERE would shrink the "all ventures" count.
SELECT
    Trade,
    count(*) AS ventures,
    count(*) FILTER (WHERE RegularsShare > 0) AS ventures_reporting,
    round(avg(RegularsShare) FILTER (WHERE RegularsShare > 0) * 100, 1) AS avg_regulars_pct
FROM ventures
GROUP BY Trade
ORDER BY ventures DESC;
