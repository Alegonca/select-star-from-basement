WITH place AS (SELECT DISTINCT vf.FirmID, vc.CountryID FROM venture_firms vf JOIN venture_countries vc USING (VentureID)),
dated AS (SELECT p.*, (SELECT min(CAST(v.MeetingDate AS DATE)) FROM ventures v JOIN venture_firms f USING (VentureID) JOIN venture_countries c USING (VentureID) WHERE f.FirmID = p.FirmID AND c.CountryID = p.CountryID) AS d,
  (SELECT min(CAST(l.ApprovedOn AS DATE)) FROM loans l JOIN loan_countries c USING (LoanID) WHERE l.FirmID = p.FirmID AND c.CountryID = p.CountryID) AS k FROM place p)
SELECT e.Type, count(*), sum(CASE WHEN k < d THEN 1 ELSE 0 END), sum(CASE WHEN k >= d THEN 1 ELSE 0 END), count(*) - count(k) FROM dated JOIN firms e USING (FirmID) GROUP BY 1;
