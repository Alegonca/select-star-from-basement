-- ordered
-- Trap: MIN(VisitedOn) over all visits may fall before approval, hiding the later one; the date test in WHERE drops ventures without a visit since.
WITH first_visit AS (
    SELECT v.VentureID, v.MeetingDate, min(x.VisitedOn) AS seen
    FROM ventures v
    LEFT JOIN visits x ON x.VentureID = v.VentureID AND x.VisitedOn >= v.MeetingDate
    GROUP BY v.VentureID, v.MeetingDate
)
SELECT coalesce(f.Type, 'Not listed') AS firm_type, count(*) AS ventures, count(w.seen) AS visited,
       round(median(date_diff('day', CAST(w.MeetingDate AS DATE), CAST(w.seen AS DATE))), 1) AS days,
       count(*) - count(w.seen) AS waiting
FROM first_visit w
JOIN venture_firms vf ON vf.VentureID = w.VentureID
LEFT JOIN firms f ON f.FirmID = vf.FirmID
GROUP BY 1
ORDER BY ventures DESC;
