-- Known-good alternative: for each loan, is there another row with the same values (an equality never matches a missing part).
WITH t AS (
    SELECT 'LoanID' AS proposal,
           sum(CASE WHEN a.LoanID IS NULL THEN 1 ELSE 0 END) AS missing,
           sum(CASE WHEN EXISTS (SELECT 1 FROM loans b WHERE b.LoanID = a.LoanID AND b.rowid <> a.rowid) THEN 1 ELSE 0 END) AS sharing
    FROM loans a
    UNION ALL
    SELECT 'FileLink' AS proposal,
           sum(CASE WHEN a.FileLink IS NULL THEN 1 ELSE 0 END) AS missing,
           sum(CASE WHEN EXISTS (SELECT 1 FROM loans b WHERE b.FileLink = a.FileLink AND b.rowid <> a.rowid) THEN 1 ELSE 0 END) AS sharing
    FROM loans a
    UNION ALL
    SELECT 'AgreementRef' AS proposal,
           sum(CASE WHEN a.AgreementRef IS NULL THEN 1 ELSE 0 END) AS missing,
           sum(CASE WHEN EXISTS (SELECT 1 FROM loans b WHERE b.AgreementRef = a.AgreementRef AND b.rowid <> a.rowid) THEN 1 ELSE 0 END) AS sharing
    FROM loans a
    UNION ALL
    SELECT 'LoanTitle' AS proposal,
           sum(CASE WHEN a.LoanTitle IS NULL THEN 1 ELSE 0 END) AS missing,
           sum(CASE WHEN EXISTS (SELECT 1 FROM loans b WHERE b.LoanTitle = a.LoanTitle AND b.rowid <> a.rowid) THEN 1 ELSE 0 END) AS sharing
    FROM loans a
    UNION ALL
    SELECT 'AgreementRef + ApprovedOn' AS proposal,
           sum(CASE WHEN a.AgreementRef IS NULL OR a.ApprovedOn IS NULL THEN 1 ELSE 0 END) AS missing,
           sum(CASE WHEN EXISTS (SELECT 1 FROM loans b WHERE b.AgreementRef = a.AgreementRef AND b.ApprovedOn = a.ApprovedOn AND b.rowid <> a.rowid) THEN 1 ELSE 0 END) AS sharing
    FROM loans a
    UNION ALL
    SELECT 'AgreementRef + SentOn' AS proposal,
           sum(CASE WHEN a.AgreementRef IS NULL OR a.SentOn IS NULL THEN 1 ELSE 0 END) AS missing,
           sum(CASE WHEN EXISTS (SELECT 1 FROM loans b WHERE b.AgreementRef = a.AgreementRef AND b.SentOn = a.SentOn AND b.rowid <> a.rowid) THEN 1 ELSE 0 END) AS sharing
    FROM loans a
    UNION ALL
    SELECT 'LoanTitle + SentOn' AS proposal,
           sum(CASE WHEN a.LoanTitle IS NULL OR a.SentOn IS NULL THEN 1 ELSE 0 END) AS missing,
           sum(CASE WHEN EXISTS (SELECT 1 FROM loans b WHERE b.LoanTitle = a.LoanTitle AND b.SentOn = a.SentOn AND b.rowid <> a.rowid) THEN 1 ELSE 0 END) AS sharing
    FROM loans a
    UNION ALL
    SELECT 'AgreementRef + LoanTitle + SentOn' AS proposal,
           sum(CASE WHEN a.AgreementRef IS NULL OR a.LoanTitle IS NULL OR a.SentOn IS NULL THEN 1 ELSE 0 END) AS missing,
           sum(CASE WHEN EXISTS (SELECT 1 FROM loans b WHERE b.AgreementRef = a.AgreementRef AND b.LoanTitle = a.LoanTitle AND b.SentOn = a.SentOn AND b.rowid <> a.rowid) THEN 1 ELSE 0 END) AS sharing
    FROM loans a
)
SELECT proposal, missing, sharing,
       CASE WHEN missing = 0 AND sharing = 0 THEN 'key' ELSE 'not a key' END
FROM t;
