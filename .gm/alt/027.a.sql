-- Known-good alternative: each row carries the size of its own group, by window.
WITH t AS (
    SELECT 'LoanID' AS proposal,
           count(*) FILTER (WHERE LoanID IS NULL) AS missing,
           count(*) FILTER (WHERE NOT (LoanID IS NULL) AND c > 1) AS sharing
    FROM (SELECT LoanID, count(*) OVER (PARTITION BY LoanID) AS c FROM loans)
    UNION ALL
    SELECT 'FileLink' AS proposal,
           count(*) FILTER (WHERE FileLink IS NULL) AS missing,
           count(*) FILTER (WHERE NOT (FileLink IS NULL) AND c > 1) AS sharing
    FROM (SELECT FileLink, count(*) OVER (PARTITION BY FileLink) AS c FROM loans)
    UNION ALL
    SELECT 'AgreementRef' AS proposal,
           count(*) FILTER (WHERE AgreementRef IS NULL) AS missing,
           count(*) FILTER (WHERE NOT (AgreementRef IS NULL) AND c > 1) AS sharing
    FROM (SELECT AgreementRef, count(*) OVER (PARTITION BY AgreementRef) AS c FROM loans)
    UNION ALL
    SELECT 'LoanTitle' AS proposal,
           count(*) FILTER (WHERE LoanTitle IS NULL) AS missing,
           count(*) FILTER (WHERE NOT (LoanTitle IS NULL) AND c > 1) AS sharing
    FROM (SELECT LoanTitle, count(*) OVER (PARTITION BY LoanTitle) AS c FROM loans)
    UNION ALL
    SELECT 'AgreementRef + ApprovedOn' AS proposal,
           count(*) FILTER (WHERE AgreementRef IS NULL OR ApprovedOn IS NULL) AS missing,
           count(*) FILTER (WHERE NOT (AgreementRef IS NULL OR ApprovedOn IS NULL) AND c > 1) AS sharing
    FROM (SELECT AgreementRef, ApprovedOn, count(*) OVER (PARTITION BY AgreementRef, ApprovedOn) AS c FROM loans)
    UNION ALL
    SELECT 'AgreementRef + SentOn' AS proposal,
           count(*) FILTER (WHERE AgreementRef IS NULL OR SentOn IS NULL) AS missing,
           count(*) FILTER (WHERE NOT (AgreementRef IS NULL OR SentOn IS NULL) AND c > 1) AS sharing
    FROM (SELECT AgreementRef, SentOn, count(*) OVER (PARTITION BY AgreementRef, SentOn) AS c FROM loans)
    UNION ALL
    SELECT 'LoanTitle + SentOn' AS proposal,
           count(*) FILTER (WHERE LoanTitle IS NULL OR SentOn IS NULL) AS missing,
           count(*) FILTER (WHERE NOT (LoanTitle IS NULL OR SentOn IS NULL) AND c > 1) AS sharing
    FROM (SELECT LoanTitle, SentOn, count(*) OVER (PARTITION BY LoanTitle, SentOn) AS c FROM loans)
    UNION ALL
    SELECT 'AgreementRef + LoanTitle + SentOn' AS proposal,
           count(*) FILTER (WHERE AgreementRef IS NULL OR LoanTitle IS NULL OR SentOn IS NULL) AS missing,
           count(*) FILTER (WHERE NOT (AgreementRef IS NULL OR LoanTitle IS NULL OR SentOn IS NULL) AND c > 1) AS sharing
    FROM (SELECT AgreementRef, LoanTitle, SentOn, count(*) OVER (PARTITION BY AgreementRef, LoanTitle, SentOn) AS c FROM loans)
)
SELECT proposal, missing, sharing,
       CASE WHEN missing + sharing = 0 THEN 'key' ELSE 'not a key' END
FROM t;
