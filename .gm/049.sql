-- unordered
-- Trap: joining on firm alone (or country alone) instead of the pair; not reducing both sides to one row per pair first.
WITH ventured AS (
    SELECT vf.FirmID, vc.CountryID, min(substr(v.MeetingDate, 1, 10)) AS first_venture
    FROM ventures v
    JOIN venture_firms vf ON vf.VentureID = v.VentureID
    JOIN venture_countries vc ON vc.VentureID = v.VentureID
    GROUP BY vf.FirmID, vc.CountryID
), lent AS (
    SELECT l.FirmID, lc.CountryID, min(substr(l.ApprovedOn, 1, 10)) AS first_loan
    FROM loans l JOIN loan_countries lc ON lc.LoanID = l.LoanID
    WHERE l.FirmID IS NOT NULL
    GROUP BY l.FirmID, lc.CountryID
)
SELECT f.Type, count(*) AS places, count(*) FILTER (WHERE b.first_loan < a.first_venture) AS till_first,
       count(*) FILTER (WHERE b.first_loan >= a.first_venture) AS till_later, count(*) FILTER (WHERE b.first_loan IS NULL) AS no_till
FROM ventured a
JOIN firms f ON f.FirmID = a.FirmID
LEFT JOIN lent b ON b.FirmID = a.FirmID AND b.CountryID = a.CountryID
GROUP BY f.Type
ORDER BY places DESC;
