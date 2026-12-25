-- Known-good alternative: the text compared as text, against the first day of the next period.
SELECT CASE WHEN ApprovedOn < '1980-01-01' THEN 'up to 1979'
            WHEN ApprovedOn < '1984-01-01' THEN '1980 to 1983'
            ELSE '1984 onwards' END AS period,
       count(LoanID) AS loans,
       sum(AmountLent) AS total,
       round(avg(datediff('day', SentOn::TIMESTAMP, ApprovedOn::TIMESTAMP)), 1) AS days
FROM loans
GROUP BY period
ORDER BY CASE period WHEN '1984 onwards' THEN 1 WHEN '1980 to 1983' THEN 2 ELSE 3 END;
