-- ordered
-- Trap: stacking the columns with UNPIVOT (or filtering out blanks while stacking) drops the NULLs, so the row count shrinks and nothing is ever missing; keep every row and count the gaps. Second catch: the text format does not tell you the type, since a column written as a timestamp may only ever hold whole days while another carries a real time of day.
WITH stacked AS (
    SELECT 'ventures.MeetingDate' AS col, MeetingDate AS v FROM ventures
    UNION ALL
    SELECT 'ventures.LastEditedOn', LastEditedOn FROM ventures
    UNION ALL
    SELECT 'firms.RegisteredOn', RegisteredOn FROM firms
    UNION ALL
    SELECT 'loans.SentOn', SentOn FROM loans
    UNION ALL
    SELECT 'loans.ApprovedOn', ApprovedOn FROM loans
    UNION ALL
    SELECT 'loans.BatchDate', BatchDate FROM loans
    UNION ALL
    SELECT 'loans.SignedOn', SignedOn FROM loans
    UNION ALL
    SELECT 'loans.StartedOn', StartedOn FROM loans
),
profile AS (
    SELECT
        col,
        count(*) AS n_rows,
        count(*) - count(v) AS n_missing,
        min(CAST(substr(v, 1, 10) AS DATE)) AS earliest,
        max(CAST(substr(v, 1, 10) AS DATE)) AS latest,
        count(*) FILTER (WHERE length(v) > 10 AND substr(v, 12, 8) <> '00:00:00') AS with_time
    FROM stacked
    GROUP BY col
)
SELECT
    col,
    n_rows,
    n_missing,
    round(100.0 * n_missing / n_rows, 1) AS pct_missing,
    earliest,
    latest,
    with_time,
    CASE WHEN with_time > 0 THEN 'TIMESTAMP' ELSE 'DATE' END AS proposed_type
FROM profile
ORDER BY pct_missing DESC, col;
