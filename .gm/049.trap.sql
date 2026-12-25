-- Naive: any loan by the firm, in any country.
WITH a AS (SELECT FirmID, CountryID, min(MeetingDate) d FROM ventures JOIN venture_firms USING (VentureID) JOIN venture_countries USING (VentureID) GROUP BY 1, 2),
b AS (SELECT FirmID, min(substr(ApprovedOn, 1, 10)) k FROM loans GROUP BY 1)
SELECT f.Type, count(*), count(*) FILTER (WHERE k < d), count(*) FILTER (WHERE k >= d), count(*) FILTER (WHERE k IS NULL)
FROM a JOIN firms f USING (FirmID) LEFT JOIN b USING (FirmID) GROUP BY 1;
