-- unordered
-- Trap: LEFT JOIN ... WHERE right side IS NULL counts blanks and orphans together.
WITH pulled AS (
    SELECT 'payments.VentureID -> ventures' AS link, a.VentureID AS num, EXISTS (SELECT 1 FROM ventures b WHERE b.VentureID = a.VentureID) AS found FROM payments a
    UNION ALL SELECT 'results.VentureID -> ventures', a.VentureID, EXISTS (SELECT 1 FROM ventures b WHERE b.VentureID = a.VentureID) FROM results a
    UNION ALL SELECT 'votes.VentureID -> ventures', a.VentureID, EXISTS (SELECT 1 FROM ventures b WHERE b.VentureID = a.VentureID) FROM votes a
    UNION ALL SELECT 'votes.StaffID -> staff', a.StaffID, EXISTS (SELECT 1 FROM staff b WHERE b.StaffID = a.StaffID) FROM votes a
    UNION ALL SELECT 'visits.VisitorID -> staff', a.VisitorID, EXISTS (SELECT 1 FROM staff b WHERE b.StaffID = a.VisitorID) FROM visits a
    UNION ALL SELECT 'visits.CountryID -> countries', a.CountryID, EXISTS (SELECT 1 FROM countries b WHERE b.CountryID = a.CountryID) FROM visits a
    UNION ALL SELECT 'letters.VentureID -> ventures', a.VentureID, EXISTS (SELECT 1 FROM ventures b WHERE b.VentureID = a.VentureID) FROM letters a
    UNION ALL SELECT 'letters.AnsweredBy -> staff', a.AnsweredBy, EXISTS (SELECT 1 FROM staff b WHERE b.StaffID = a.AnsweredBy) FROM letters a
    UNION ALL SELECT 'expenses.VisitID -> visits', a.VisitID, EXISTS (SELECT 1 FROM visits b WHERE b.VisitID = a.VisitID) FROM expenses a
    UNION ALL SELECT 'meetings.ChairID -> staff', a.ChairID, EXISTS (SELECT 1 FROM staff b WHERE b.StaffID = a.ChairID) FROM meetings a
    UNION ALL SELECT 'venture_firms.FirmID -> firms', a.FirmID, EXISTS (SELECT 1 FROM firms b WHERE b.FirmID = a.FirmID) FROM venture_firms a
    UNION ALL SELECT 'loans.FirmID -> firms', a.FirmID, EXISTS (SELECT 1 FROM firms b WHERE b.FirmID = a.FirmID) FROM loans a
), tally AS (
    SELECT link, count(*) AS n, count(*) FILTER (WHERE num IS NULL) AS empty, count(*) FILTER (WHERE num IS NOT NULL AND NOT found) AS nowhere
    FROM pulled GROUP BY link
)
SELECT link, n, empty, nowhere, CASE WHEN nowhere > 0 THEN 'cut' WHEN empty > 0 THEN 'loose' ELSE 'tight' END AS verdict
FROM tally;
