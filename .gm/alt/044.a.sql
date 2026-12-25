SELECT s.Floor, count(s.LeftOn), count(n), coalesce(sum(n), 0) FROM staff s
LEFT JOIN (SELECT b.StaffID, count(*) n FROM votes b JOIN ventures v USING (VentureID) JOIN staff t USING (StaffID) WHERE t.LeftOn < v.MeetingDate GROUP BY 1) k ON k.StaffID = s.StaffID
WHERE s.Floor IS NOT NULL GROUP BY 1;
