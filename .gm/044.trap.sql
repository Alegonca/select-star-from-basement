-- Naive: the test on the dates in WHERE throws out the leavers who stayed away.
SELECT s.Floor, count(DISTINCT s.StaffID), count(DISTINCT b.StaffID), count(b.VoteID)
FROM staff s LEFT JOIN votes b ON b.StaffID = s.StaffID LEFT JOIN ventures v ON v.VentureID = b.VentureID
WHERE v.MeetingDate > s.LeftOn GROUP BY s.Floor ORDER BY 1;
