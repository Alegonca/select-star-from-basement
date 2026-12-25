-- Known-good alternative: table and column kept apart until the end, the time read off the tail of the text.
WITH stacked AS (
    SELECT 'ventures' AS tbl, 'MeetingDate' AS c, MeetingDate AS v FROM ventures
    UNION ALL
    SELECT 'ventures' AS tbl, 'LastEditedOn' AS c, LastEditedOn AS v FROM ventures
    UNION ALL
    SELECT 'firms' AS tbl, 'RegisteredOn' AS c, RegisteredOn AS v FROM firms
    UNION ALL
    SELECT 'loans' AS tbl, 'SentOn' AS c, SentOn AS v FROM loans
    UNION ALL
    SELECT 'loans' AS tbl, 'ApprovedOn' AS c, ApprovedOn AS v FROM loans
    UNION ALL
    SELECT 'loans' AS tbl, 'BatchDate' AS c, BatchDate AS v FROM loans
    UNION ALL
    SELECT 'loans' AS tbl, 'SignedOn' AS c, SignedOn AS v FROM loans
    UNION ALL
    SELECT 'loans' AS tbl, 'StartedOn' AS c, StartedOn AS v FROM loans
)
SELECT tbl || '.' || c AS col,
       count(*) AS n,
       count_if(v IS NULL) AS gaps,
       round(count_if(v IS NULL) * 100.0 / count(*), 1) AS pct,
       min(strptime(substr(v, 1, 10), '%Y-%m-%d'))::DATE,
       max(strptime(substr(v, 1, 10), '%Y-%m-%d'))::DATE,
       count_if(substr(v, 12) NOT IN ('', '00:00:00.000Z')) AS timed,
       if(count_if(substr(v, 12) NOT IN ('', '00:00:00.000Z')) > 0, 'TIMESTAMP', 'DATE')
FROM stacked
GROUP BY tbl, c
ORDER BY pct DESC, col;
