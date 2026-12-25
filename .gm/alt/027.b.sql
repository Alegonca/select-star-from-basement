-- Known-good alternative: complete rows only, grouped, the crowded groups kept by HAVING.
WITH t AS (
    SELECT 'LoanID' AS proposal,
           (SELECT count(*) FROM loans) - (SELECT count(*) FROM loans WHERE LoanID IS NOT NULL) AS missing,
           (SELECT coalesce(sum(n), 0) FROM (SELECT count(*) AS n FROM loans WHERE LoanID IS NOT NULL GROUP BY LoanID HAVING count(*) > 1)) AS sharing
    UNION ALL
    SELECT 'FileLink' AS proposal,
           (SELECT count(*) FROM loans) - (SELECT count(*) FROM loans WHERE FileLink IS NOT NULL) AS missing,
           (SELECT coalesce(sum(n), 0) FROM (SELECT count(*) AS n FROM loans WHERE FileLink IS NOT NULL GROUP BY FileLink HAVING count(*) > 1)) AS sharing
    UNION ALL
    SELECT 'AgreementRef' AS proposal,
           (SELECT count(*) FROM loans) - (SELECT count(*) FROM loans WHERE AgreementRef IS NOT NULL) AS missing,
           (SELECT coalesce(sum(n), 0) FROM (SELECT count(*) AS n FROM loans WHERE AgreementRef IS NOT NULL GROUP BY AgreementRef HAVING count(*) > 1)) AS sharing
    UNION ALL
    SELECT 'LoanTitle' AS proposal,
           (SELECT count(*) FROM loans) - (SELECT count(*) FROM loans WHERE LoanTitle IS NOT NULL) AS missing,
           (SELECT coalesce(sum(n), 0) FROM (SELECT count(*) AS n FROM loans WHERE LoanTitle IS NOT NULL GROUP BY LoanTitle HAVING count(*) > 1)) AS sharing
    UNION ALL
    SELECT 'AgreementRef + ApprovedOn' AS proposal,
           (SELECT count(*) FROM loans) - (SELECT count(*) FROM loans WHERE AgreementRef IS NOT NULL AND ApprovedOn IS NOT NULL) AS missing,
           (SELECT coalesce(sum(n), 0) FROM (SELECT count(*) AS n FROM loans WHERE AgreementRef IS NOT NULL AND ApprovedOn IS NOT NULL GROUP BY AgreementRef, ApprovedOn HAVING count(*) > 1)) AS sharing
    UNION ALL
    SELECT 'AgreementRef + SentOn' AS proposal,
           (SELECT count(*) FROM loans) - (SELECT count(*) FROM loans WHERE AgreementRef IS NOT NULL AND SentOn IS NOT NULL) AS missing,
           (SELECT coalesce(sum(n), 0) FROM (SELECT count(*) AS n FROM loans WHERE AgreementRef IS NOT NULL AND SentOn IS NOT NULL GROUP BY AgreementRef, SentOn HAVING count(*) > 1)) AS sharing
    UNION ALL
    SELECT 'LoanTitle + SentOn' AS proposal,
           (SELECT count(*) FROM loans) - (SELECT count(*) FROM loans WHERE LoanTitle IS NOT NULL AND SentOn IS NOT NULL) AS missing,
           (SELECT coalesce(sum(n), 0) FROM (SELECT count(*) AS n FROM loans WHERE LoanTitle IS NOT NULL AND SentOn IS NOT NULL GROUP BY LoanTitle, SentOn HAVING count(*) > 1)) AS sharing
    UNION ALL
    SELECT 'AgreementRef + LoanTitle + SentOn' AS proposal,
           (SELECT count(*) FROM loans) - (SELECT count(*) FROM loans WHERE AgreementRef IS NOT NULL AND LoanTitle IS NOT NULL AND SentOn IS NOT NULL) AS missing,
           (SELECT coalesce(sum(n), 0) FROM (SELECT count(*) AS n FROM loans WHERE AgreementRef IS NOT NULL AND LoanTitle IS NOT NULL AND SentOn IS NOT NULL GROUP BY AgreementRef, LoanTitle, SentOn HAVING count(*) > 1)) AS sharing
)
SELECT proposal, missing, sharing,
       CASE WHEN missing = 0 AND sharing = 0 THEN 'key' WHEN missing > 0 OR sharing > 0 THEN 'not a key' END
FROM t;
