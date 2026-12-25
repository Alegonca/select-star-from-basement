-- Known-good alternative: one SELECT per column, the days kept as text, the time found by pattern.
WITH t AS (
    SELECT 'ventures.MeetingDate' AS col, count(*) AS n, count(*) - count(MeetingDate) AS gaps,
           min(left(MeetingDate, 10)) AS first_day, max(left(MeetingDate, 10)) AS last_day,
           count(*) FILTER (WHERE MeetingDate LIKE '%T%' AND MeetingDate NOT LIKE '%T00:00:00%') AS timed
    FROM ventures
    UNION ALL
    SELECT 'ventures.LastEditedOn' AS col, count(*) AS n, count(*) - count(LastEditedOn) AS gaps,
           min(left(LastEditedOn, 10)) AS first_day, max(left(LastEditedOn, 10)) AS last_day,
           count(*) FILTER (WHERE LastEditedOn LIKE '%T%' AND LastEditedOn NOT LIKE '%T00:00:00%') AS timed
    FROM ventures
    UNION ALL
    SELECT 'firms.RegisteredOn' AS col, count(*) AS n, count(*) - count(RegisteredOn) AS gaps,
           min(left(RegisteredOn, 10)) AS first_day, max(left(RegisteredOn, 10)) AS last_day,
           count(*) FILTER (WHERE RegisteredOn LIKE '%T%' AND RegisteredOn NOT LIKE '%T00:00:00%') AS timed
    FROM firms
    UNION ALL
    SELECT 'loans.SentOn' AS col, count(*) AS n, count(*) - count(SentOn) AS gaps,
           min(left(SentOn, 10)) AS first_day, max(left(SentOn, 10)) AS last_day,
           count(*) FILTER (WHERE SentOn LIKE '%T%' AND SentOn NOT LIKE '%T00:00:00%') AS timed
    FROM loans
    UNION ALL
    SELECT 'loans.ApprovedOn' AS col, count(*) AS n, count(*) - count(ApprovedOn) AS gaps,
           min(left(ApprovedOn, 10)) AS first_day, max(left(ApprovedOn, 10)) AS last_day,
           count(*) FILTER (WHERE ApprovedOn LIKE '%T%' AND ApprovedOn NOT LIKE '%T00:00:00%') AS timed
    FROM loans
    UNION ALL
    SELECT 'loans.BatchDate' AS col, count(*) AS n, count(*) - count(BatchDate) AS gaps,
           min(left(BatchDate, 10)) AS first_day, max(left(BatchDate, 10)) AS last_day,
           count(*) FILTER (WHERE BatchDate LIKE '%T%' AND BatchDate NOT LIKE '%T00:00:00%') AS timed
    FROM loans
    UNION ALL
    SELECT 'loans.SignedOn' AS col, count(*) AS n, count(*) - count(SignedOn) AS gaps,
           min(left(SignedOn, 10)) AS first_day, max(left(SignedOn, 10)) AS last_day,
           count(*) FILTER (WHERE SignedOn LIKE '%T%' AND SignedOn NOT LIKE '%T00:00:00%') AS timed
    FROM loans
    UNION ALL
    SELECT 'loans.StartedOn' AS col, count(*) AS n, count(*) - count(StartedOn) AS gaps,
           min(left(StartedOn, 10)) AS first_day, max(left(StartedOn, 10)) AS last_day,
           count(*) FILTER (WHERE StartedOn LIKE '%T%' AND StartedOn NOT LIKE '%T00:00:00%') AS timed
    FROM loans
)
SELECT col, n, gaps, round(gaps * 100.0 / n, 1) AS pct, first_day, last_day, timed,
       CASE WHEN timed >= 1 THEN 'TIMESTAMP' ELSE 'DATE' END
FROM t
ORDER BY pct DESC, col ASC;
