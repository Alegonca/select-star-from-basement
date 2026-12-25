-- Naive: tests one direction only. It asks whether the stored regions are found among the country regions and calls that exact, with "partial" meaning only some stored regions were found. A loan spanning several regions but storing one of them passes as a perfect copy.
WITH base AS (
    SELECT 'ventures' AS tbl, VentureID::VARCHAR AS id FROM ventures
    UNION ALL
    SELECT 'loans', LoanID FROM loans
),
country_rows AS (
    SELECT 'ventures' AS tbl, pc.VentureID::VARCHAR AS id, c.Region AS region
    FROM venture_countries pc JOIN countries c USING (CountryID)
    UNION ALL
    SELECT 'loans', rc.LoanID, c.Region
    FROM loan_countries rc JOIN countries c USING (CountryID)
),
stored AS (
    SELECT DISTINCT 'ventures' AS tbl, VentureID::VARCHAR AS id, Name AS region FROM venture_regions
    UNION ALL
    SELECT 'loans', LoanID, Region FROM loans WHERE Region IS NOT NULL
),
per_row AS (
    SELECT
        b.tbl,
        b.id,
        (SELECT count(*) FROM (SELECT 'ventures' AS tbl, VentureID::VARCHAR AS id FROM venture_countries UNION ALL SELECT 'loans', LoanID FROM loan_countries) c WHERE c.tbl = b.tbl AND c.id = b.id) AS n,
        (SELECT count(*) FROM stored s WHERE s.tbl = b.tbl AND s.id = b.id) AS n_stored,
        (SELECT count(*) FROM stored s WHERE s.tbl = b.tbl AND s.id = b.id
           AND EXISTS (SELECT 1 FROM country_rows c WHERE c.tbl = s.tbl AND c.id = s.id AND c.region = s.region)) AS n_found
    FROM base b
)
SELECT
    tbl,
    CASE WHEN n = 0 THEN 'none' WHEN n = 1 THEN 'one' ELSE 'several' END AS countries,
    count(*) AS n_rows,
    count(*) FILTER (WHERE n_stored > 0 AND n_found = n_stored) AS exact,
    count(*) FILTER (WHERE n_found > 0 AND n_found < n_stored) AS partial,
    count(*) FILTER (WHERE n_found = 0) AS other
FROM per_row
GROUP BY 1, 2;
