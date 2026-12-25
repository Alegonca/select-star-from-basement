-- Known-good alternative: the one loan without a usable name patched by its id.
SELECT CASE WHEN LoanID = '7906-15377' THEN 'Static Sea' ELSE Region END AS region,
       count(*) AS loans,
       count(*) FILTER (WHERE Status = 'Repaid' OR Status = 'Closed'),
       count(*) FILTER (WHERE Status = 'Paying Out'),
       count(*) FILTER (WHERE Status = 'Cancelled'),
       count(*) FILTER (WHERE Status <> 'Repaid' AND Status <> 'Closed' AND Status <> 'Paying Out' AND Status <> 'Cancelled')
FROM loans
GROUP BY 1
ORDER BY loans DESC;
