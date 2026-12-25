-- unordered
-- Trap: "rows minus distinct values" is the surplus, not the number of loans that share a value (and a combination tested by gluing columns together goes blank when one part is missing); a key needs no missing part AND no shared combination, so group on the columns themselves and count the rows in groups larger than one.
WITH groups AS (
    SELECT 'LoanID' AS candidate, LoanID IS NULL AS missing, count(*) AS n
    FROM loans GROUP BY LoanID
    UNION ALL
    SELECT 'FileLink', FileLink IS NULL, count(*)
    FROM loans GROUP BY FileLink
    UNION ALL
    SELECT 'AgreementRef', AgreementRef IS NULL, count(*)
    FROM loans GROUP BY AgreementRef
    UNION ALL
    SELECT 'LoanTitle', LoanTitle IS NULL, count(*)
    FROM loans GROUP BY LoanTitle
    UNION ALL
    SELECT 'AgreementRef + ApprovedOn',
           AgreementRef IS NULL OR ApprovedOn IS NULL, count(*)
    FROM loans GROUP BY AgreementRef, ApprovedOn
    UNION ALL
    SELECT 'AgreementRef + SentOn',
           AgreementRef IS NULL OR SentOn IS NULL, count(*)
    FROM loans GROUP BY AgreementRef, SentOn
    UNION ALL
    SELECT 'LoanTitle + SentOn',
           LoanTitle IS NULL OR SentOn IS NULL, count(*)
    FROM loans GROUP BY LoanTitle, SentOn
    UNION ALL
    SELECT 'AgreementRef + LoanTitle + SentOn',
           AgreementRef IS NULL OR LoanTitle IS NULL OR SentOn IS NULL, count(*)
    FROM loans GROUP BY AgreementRef, LoanTitle, SentOn
),
profile AS (
    SELECT
        candidate,
        coalesce(sum(n) FILTER (WHERE missing), 0) AS rows_missing_a_part,
        coalesce(sum(n) FILTER (WHERE NOT missing AND n > 1), 0) AS rows_sharing
    FROM groups
    GROUP BY candidate
)
SELECT
    candidate,
    rows_missing_a_part,
    rows_sharing,
    CASE WHEN rows_missing_a_part = 0 AND rows_sharing = 0 THEN 'key' ELSE 'not a key' END AS verdict
FROM profile;
