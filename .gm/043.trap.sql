-- Naive: join both lists, count distinct, sum the money.
SELECT s.Floor, count(DISTINCT s.StaffID), count(DISTINCT x.VisitID), round(sum(e.Amount), 2), round(sum(e.Amount) FILTER (WHERE e.VisitID IS NULL), 2)
FROM staff s LEFT JOIN visits x ON x.VisitorID = s.StaffID LEFT JOIN expenses e ON e.StaffID = s.StaffID
WHERE s.Floor IS NOT NULL GROUP BY s.Floor ORDER BY 4 DESC;
