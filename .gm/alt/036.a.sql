-- Known-good alternative: walks upwards from each person still here.
WITH RECURSIVE top AS (SELECT StaffID FROM staff WHERE ManagerID IS NULL),
up AS (
    SELECT StaffID AS person, Salary, ManagerID AS at_id, 1 AS steps FROM staff WHERE LeftOn IS NULL AND ManagerID IS NOT NULL
    UNION ALL
    SELECT u.person, u.Salary, s.ManagerID, u.steps + 1 FROM up u JOIN staff s ON s.StaffID = u.at_id WHERE s.ManagerID IS NOT NULL
)
SELECT h.Name, h.Floor, sum(CASE WHEN u.steps = 1 THEN 1 ELSE 0 END), count(*), sum(u.Salary)
FROM up u JOIN staff h ON h.StaffID = u.at_id JOIN top ON h.ManagerID = top.StaffID
GROUP BY ALL ORDER BY 4 DESC, 1;
