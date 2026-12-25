-- Naive: lets AVG and COUNT deal with the blanks, and so counts every zero as a real figure.
SELECT
    Trade,
    count(*) AS ventures,
    count(RegularsShare) AS ventures_reporting,
    round(avg(RegularsShare) * 100, 1) AS avg_regulars_pct
FROM ventures
GROUP BY Trade
ORDER BY ventures DESC;
