-- Known-good alternative: every value turned into a real timestamp and compared with its own midnight.
WITH stacked AS (
    SELECT 'ventures.MeetingDate' AS col, MeetingDate AS raw, CAST(MeetingDate AS TIMESTAMP) AS ts FROM ventures
    UNION ALL
    SELECT 'ventures.LastEditedOn' AS col, LastEditedOn AS raw, CAST(LastEditedOn AS TIMESTAMP) AS ts FROM ventures
    UNION ALL
    SELECT 'firms.RegisteredOn' AS col, RegisteredOn AS raw, CAST(RegisteredOn AS TIMESTAMP) AS ts FROM firms
    UNION ALL
    SELECT 'loans.SentOn' AS col, SentOn AS raw, CAST(SentOn AS TIMESTAMP) AS ts FROM loans
    UNION ALL
    SELECT 'loans.ApprovedOn' AS col, ApprovedOn AS raw, CAST(ApprovedOn AS TIMESTAMP) AS ts FROM loans
    UNION ALL
    SELECT 'loans.BatchDate' AS col, BatchDate AS raw, CAST(BatchDate AS TIMESTAMP) AS ts FROM loans
    UNION ALL
    SELECT 'loans.SignedOn' AS col, SignedOn AS raw, CAST(SignedOn AS TIMESTAMP) AS ts FROM loans
    UNION ALL
    SELECT 'loans.StartedOn' AS col, StartedOn AS raw, CAST(StartedOn AS TIMESTAMP) AS ts FROM loans
),
p AS (
    SELECT col,
           count(*) AS n,
           sum(CASE WHEN raw IS NULL THEN 1 ELSE 0 END) AS gaps,
           CAST(min(ts) AS DATE) AS d1,
           CAST(max(ts) AS DATE) AS d2,
           sum(CASE WHEN ts <> date_trunc('day', ts) THEN 1 ELSE 0 END) AS timed
    FROM stacked
    GROUP BY col
)
SELECT col, n, gaps, round(100.0 * gaps / n, 1), d1, d2, timed,
       CASE WHEN timed = 0 THEN 'DATE' ELSE 'TIMESTAMP' END
FROM p
ORDER BY 4 DESC, 1;
