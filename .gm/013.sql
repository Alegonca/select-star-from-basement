-- ordered
-- Trap: text timestamps with holes and out-of-order pairs. Some loans are recorded as approved before submission or effective before approval, and some have no start date. Filtering those rows out in WHERE shrinks the loan counts; leaving the negative gaps in shifts the medians.
WITH d AS (
    SELECT
        CAST(SentOn AS DATE) AS submitted,
        CAST(ApprovedOn AS DATE) AS approved,
        CAST(StartedOn AS DATE) AS effective
    FROM loans
)
SELECT
    year(approved) AS yr,
    count(*) AS loans,
    round(median(approved - submitted) FILTER (WHERE submitted <= approved), 1) AS median_days_to_approval,
    round(median(effective - approved) FILTER (WHERE effective >= approved), 1) AS median_days_to_effective,
    count(*) FILTER (WHERE effective IS NULL) AS not_effective
FROM d
GROUP BY 1
ORDER BY 1 DESC;
