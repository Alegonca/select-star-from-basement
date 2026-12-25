-- ordered
-- Trap: the period names do not sort in calendar order, so ORDER BY the name, in either direction, puts the rows in the wrong order; the sort has to come from the dates.
-- Second trap, on copies of the records where the dates carry a time on the end: the dates are text, so '1979-12-31T00:00:00.000Z' <= '1979-12-31' is false and the loans approved on the last day of a period slide into the next one. Only the first ten characters are used here, which is right with or without the time.
SELECT
    CASE
        WHEN substr(ApprovedOn, 1, 10) <= '1979-12-31' THEN 'up to 1979'
        WHEN substr(ApprovedOn, 1, 10) <= '1983-12-31' THEN '1980 to 1983'
        ELSE '1984 onwards'
    END AS period,
    count(*) AS loans,
    sum(AmountLent) AS approved_money,
    round(avg(date_diff('day',
                        CAST(substr(SentOn, 1, 10) AS DATE),
                        CAST(substr(ApprovedOn, 1, 10) AS DATE))), 1) AS avg_days_to_approval
FROM loans
GROUP BY period
ORDER BY min(substr(ApprovedOn, 1, 10)) DESC;
