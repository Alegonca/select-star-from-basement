WITH late AS (SELECT v.VentureID, x.VisitedOn, row_number() OVER (PARTITION BY v.VentureID ORDER BY x.VisitedOn) AS n
  FROM visits x JOIN ventures v USING (VentureID) WHERE x.VisitedOn >= v.MeetingDate),
one AS (SELECT v.*, late.VisitedOn AS seen FROM ventures v LEFT JOIN late ON late.VentureID = v.VentureID AND late.n = 1)
SELECT CASE WHEN f.FirmID IS NULL THEN 'Not listed' ELSE f.Type END, count(*), count(seen), round(median(CAST(seen AS DATE) - CAST(MeetingDate AS DATE)), 1), count(*) FILTER (WHERE seen IS NULL)
FROM one JOIN venture_firms vf USING (VentureID) LEFT JOIN firms f ON f.FirmID = vf.FirmID GROUP BY 1 ORDER BY 2 DESC;
