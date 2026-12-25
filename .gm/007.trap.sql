-- Naive: both sets joined to the region at once. Counts survive thanks to DISTINCT, money is multiplied.
SELECT pr.Name AS region,
       count(DISTINCT p.VentureID) AS ventures,
       sum(p.HouseMoney) AS house_total,
       count(DISTINCT r.LoanID) AS loans,
       sum(r.AmountLent) AS loan_money
FROM venture_regions pr
JOIN ventures p ON p.VentureID = pr.VentureID
JOIN loans r ON r.Region = pr.Name
GROUP BY pr.Name
ORDER BY house_total DESC;
