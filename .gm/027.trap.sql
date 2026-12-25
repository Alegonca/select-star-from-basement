-- Naive: takes the row count minus count(DISTINCT ...) on the column, or on the columns glued together, as the number of loans in the way. That is the surplus, not the loans that share a value, and a missing part blanks the whole glued value.
SELECT 'LoanID' AS candidate, count(*) - count(LoanID) AS missing,
       count(*) - count(DISTINCT LoanID) AS sharing,
       CASE WHEN count(*) = count(DISTINCT LoanID) THEN 'key' ELSE 'not a key' END AS verdict
FROM loans
UNION ALL
SELECT 'FileLink', count(*) - count(FileLink), count(*) - count(DISTINCT FileLink),
       CASE WHEN count(*) = count(DISTINCT FileLink) THEN 'key' ELSE 'not a key' END
FROM loans
UNION ALL
SELECT 'AgreementRef', count(*) - count(AgreementRef), count(*) - count(DISTINCT AgreementRef),
       CASE WHEN count(*) = count(DISTINCT AgreementRef) THEN 'key' ELSE 'not a key' END
FROM loans
UNION ALL
SELECT 'LoanTitle', count(*) - count(LoanTitle), count(*) - count(DISTINCT LoanTitle),
       CASE WHEN count(*) = count(DISTINCT LoanTitle) THEN 'key' ELSE 'not a key' END
FROM loans
UNION ALL
SELECT 'AgreementRef + ApprovedOn',
       count(*) - count(AgreementRef || ApprovedOn),
       count(*) - count(DISTINCT AgreementRef || ApprovedOn),
       CASE WHEN count(*) = count(DISTINCT AgreementRef || ApprovedOn) THEN 'key' ELSE 'not a key' END
FROM loans
UNION ALL
SELECT 'AgreementRef + SentOn',
       count(*) - count(AgreementRef || SentOn),
       count(*) - count(DISTINCT AgreementRef || SentOn),
       CASE WHEN count(*) = count(DISTINCT AgreementRef || SentOn) THEN 'key' ELSE 'not a key' END
FROM loans
UNION ALL
SELECT 'LoanTitle + SentOn',
       count(*) - count(LoanTitle || SentOn),
       count(*) - count(DISTINCT LoanTitle || SentOn),
       CASE WHEN count(*) = count(DISTINCT LoanTitle || SentOn) THEN 'key' ELSE 'not a key' END
FROM loans
UNION ALL
SELECT 'AgreementRef + LoanTitle + SentOn',
       count(*) - count(AgreementRef || LoanTitle || SentOn),
       count(*) - count(DISTINCT AgreementRef || LoanTitle || SentOn),
       CASE WHEN count(*) = count(DISTINCT AgreementRef || LoanTitle || SentOn) THEN 'key' ELSE 'not a key' END
FROM loans;
