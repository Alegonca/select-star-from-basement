-- Naive: compares the text dates straight against 'YYYY-MM-DD' cut-offs and sorts by the period's name.
SELECT
    CASE
        WHEN ApprovedOn <= '1979-12-31' THEN 'up to 1979'
        WHEN ApprovedOn <= '1983-12-31' THEN '1980 to 1983'
        ELSE '1984 onwards'
    END AS period,
    count(*) AS loans,
    sum(AmountLent) AS approved_money,
    round(avg(date_diff('day',
                        CAST(substr(SentOn, 1, 10) AS DATE),
                        CAST(substr(ApprovedOn, 1, 10) AS DATE))), 1) AS avg_days_to_approval
FROM loans
GROUP BY period
ORDER BY period DESC;
