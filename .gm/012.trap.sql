-- Naive: group the rows that exist and LAG over them. Empty years are missing and each change is measured against the last year that had approvals.
SELECT
    year(CAST(MeetingDate AS DATE)) AS yr,
    count(*) AS n,
    sum(HouseMoney) AS total,
    sum(HouseMoney) - lag(sum(HouseMoney)) OVER (ORDER BY year(CAST(MeetingDate AS DATE))) AS change_money
FROM ventures
WHERE Trade = 'Food' AND Ownership = 'Private'
GROUP BY 1
ORDER BY 1 DESC;
