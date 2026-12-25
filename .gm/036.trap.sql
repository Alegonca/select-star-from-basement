-- Naive: filters on the leaving date while walking.
WITH RECURSIVE below AS (
    SELECT h.StaffID AS head, s.StaffID, 1 AS depth
    FROM staff h JOIN staff s ON s.ManagerID = h.StaffID AND s.LeftOn IS NULL
    WHERE h.ManagerID IN (SELECT StaffID FROM staff WHERE ManagerID IS NULL)
    UNION ALL
    SELECT b.head, s.StaffID, b.depth + 1 FROM below b JOIN staff s ON s.ManagerID = b.StaffID AND s.LeftOn IS NULL
)
SELECT h.Name, h.Floor, count(*) FILTER (WHERE b.depth = 1), count(*), sum(s.Salary)
FROM below b JOIN staff s ON s.StaffID = b.StaffID JOIN staff h ON h.StaffID = b.head
GROUP BY h.StaffID, h.Name, h.Floor ORDER BY 4 DESC, 1;
