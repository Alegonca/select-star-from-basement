-- Naive: stacks the date columns with UNPIVOT, which leaves out the NULLs, so every column looks complete; and proposes the type from the length of the text.
WITH stacked AS (
    SELECT 'ventures.' || name AS col, v
    FROM (SELECT MeetingDate, LastEditedOn FROM ventures)
    UNPIVOT (v FOR name IN (MeetingDate, LastEditedOn))
    UNION ALL
    SELECT 'firms.' || name, v
    FROM (SELECT RegisteredOn FROM firms)
    UNPIVOT (v FOR name IN (RegisteredOn))
    UNION ALL
    SELECT 'loans.' || name, v
    FROM (SELECT SentOn, ApprovedOn, BatchDate, SignedOn, StartedOn FROM loans)
    UNPIVOT (v FOR name IN (SentOn, ApprovedOn, BatchDate, SignedOn, StartedOn))
)
SELECT
    col,
    count(*) AS n_rows,
    count(*) - count(v) AS n_missing,
    round(100.0 * (count(*) - count(v)) / count(*), 1) AS pct_missing,
    min(CAST(substr(v, 1, 10) AS DATE)) AS earliest,
    max(CAST(substr(v, 1, 10) AS DATE)) AS latest,
    count(*) FILTER (WHERE length(v) > 10) AS with_time,
    CASE WHEN max(length(v)) > 10 THEN 'TIMESTAMP' ELSE 'DATE' END AS proposed_type
FROM stacked
GROUP BY col
ORDER BY pct_missing DESC, col;
