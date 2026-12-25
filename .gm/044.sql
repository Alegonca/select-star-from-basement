-- unordered
-- Trap: the vote carries no date, so all votes of leavers get counted; and the date test in WHERE drops leavers who never came back.
WITH late AS (
    SELECT b.VoteID, b.StaffID
    FROM votes b
    JOIN staff s ON s.StaffID = b.StaffID
    JOIN ventures v ON v.VentureID = b.VentureID
    WHERE v.MeetingDate > s.LeftOn
)
SELECT s.Floor, count(DISTINCT s.StaffID) FILTER (WHERE s.LeftOn IS NOT NULL) AS left_us,
       count(DISTINCT late.StaffID) AS came_back, count(late.VoteID) AS late_votes
FROM staff s
LEFT JOIN late ON late.StaffID = s.StaffID
WHERE s.Floor IS NOT NULL
GROUP BY s.Floor
ORDER BY s.Floor;
