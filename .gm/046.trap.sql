-- Naive: the first visit of all, then a test on it.
WITH w AS (SELECT v.VentureID, v.MeetingDate, min(x.VisitedOn) AS seen FROM ventures v LEFT JOIN visits x ON x.VentureID = v.VentureID GROUP BY 1, 2)
SELECT coalesce(f.Type, 'Not listed'), count(*), count(*) FILTER (WHERE seen >= MeetingDate),
       round(median(date_diff('day', CAST(MeetingDate AS DATE), CAST(seen AS DATE))) FILTER (WHERE seen >= MeetingDate), 1), count(*) - count(*) FILTER (WHERE seen >= MeetingDate)
FROM w JOIN venture_firms vf USING (VentureID) LEFT JOIN firms f USING (FirmID) GROUP BY 1 ORDER BY 2 DESC;
