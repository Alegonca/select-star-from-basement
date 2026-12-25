-- ordered
-- Trap: visits and expenses both hang off a person, so joining both multiplies the money. A claim naming an unknown visit still names one.
WITH went AS (
    SELECT VisitorID, count(*) AS n FROM visits GROUP BY VisitorID
), claimed AS (
    SELECT StaffID, sum(Amount) AS total, coalesce(sum(Amount) FILTER (WHERE VisitID IS NULL), 0) AS loose
    FROM expenses GROUP BY StaffID
)
SELECT s.Floor, count(*) AS people, coalesce(sum(w.n), 0) AS visits,
       round(coalesce(sum(c.total), 0), 2) AS claimed, round(coalesce(sum(c.loose), 0), 2) AS no_visit
FROM staff s
LEFT JOIN went w ON w.VisitorID = s.StaffID
LEFT JOIN claimed c ON c.StaffID = s.StaffID
WHERE s.Floor IS NOT NULL
GROUP BY s.Floor
ORDER BY claimed DESC;
