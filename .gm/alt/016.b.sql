-- Known-good alternative: a name that is not one of the four, or is missing, replaced by hand; the last column by subtraction.
SELECT CASE WHEN Region IN ('Neon Strand', 'Static Sea', 'Vector Alps', 'Chrome Belt')
            THEN Region ELSE 'Static Sea' END AS region,
       count(*) AS loans,
       count_if(Status IN ('Repaid', 'Closed')),
       count_if(Status = 'Paying Out'),
       count_if(Status = 'Cancelled'),
       count(*) - count_if(Status IN ('Repaid', 'Closed', 'Paying Out', 'Cancelled'))
FROM loans
GROUP BY 1
ORDER BY 2 DESC;
