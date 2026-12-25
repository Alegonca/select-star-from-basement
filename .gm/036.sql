-- ordered
-- Trap: testing LeftOn inside the recursion stops the walk at people who left and loses everyone below them.
WITH RECURSIVE below AS (
    SELECT h.StaffID AS head, s.StaffID, 1 AS depth
    FROM staff h
    JOIN staff s ON s.ManagerID = h.StaffID
    WHERE h.ManagerID IN (SELECT StaffID FROM staff WHERE ManagerID IS NULL)
    UNION ALL
    SELECT b.head, s.StaffID, b.depth + 1
    FROM below b
    JOIN staff s ON s.ManagerID = b.StaffID
)
SELECT h.Name, h.Floor,
       count(*) FILTER (WHERE b.depth = 1) AS direct,
       count(*) AS everyone,
       sum(s.Salary) AS salaries
FROM below b
JOIN staff s ON s.StaffID = b.StaffID AND s.LeftOn IS NULL
JOIN staff h ON h.StaffID = b.head
GROUP BY h.StaffID, h.Name, h.Floor
ORDER BY everyone DESC, h.Name;
