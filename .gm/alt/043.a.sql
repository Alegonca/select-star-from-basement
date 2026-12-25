WITH per AS (SELECT Floor, (SELECT count(*) FROM visits x WHERE x.VisitorID = s.StaffID) v,
  (SELECT sum(Amount) FROM expenses e WHERE e.StaffID = s.StaffID) a,
  (SELECT sum(Amount) FROM expenses e WHERE e.StaffID = s.StaffID AND e.VisitID IS NULL) l FROM staff s WHERE Floor <> '')
SELECT Floor, count(*), sum(v), round(sum(a), 2), round(coalesce(sum(l), 0), 2) FROM per GROUP BY 1 ORDER BY 4 DESC;
