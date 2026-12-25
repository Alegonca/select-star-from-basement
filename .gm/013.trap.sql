-- Naive: keep only loans with all three dates, then take medians of whatever the subtraction gives. Counts shrink, the "no start date" column is always 0, and negative gaps sit inside the medians.
WITH d AS (
    SELECT
        CAST(SentOn AS DATE) AS submitted,
        CAST(ApprovedOn AS DATE) AS approved,
        CAST(StartedOn AS DATE) AS effective
    FROM loans
    WHERE SentOn IS NOT NULL AND ApprovedOn IS NOT NULL AND StartedOn IS NOT NULL
)
SELECT
    year(approved) AS yr,
    count(*) AS loans,
    round(median(approved - submitted), 1),
    round(median(effective - approved), 1),
    count(*) FILTER (WHERE effective IS NULL)
FROM d
GROUP BY 1
ORDER BY 1 DESC;
