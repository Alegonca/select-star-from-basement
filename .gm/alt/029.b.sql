-- Known-good alternative: four counts per row: stored, derived, stored and not derived, derived and not stored.
WITH country_rows AS (
    SELECT 'ventures' AS tbl, CAST(pc.VentureID AS VARCHAR) AS id, c.Region AS region
    FROM venture_countries pc INNER JOIN countries c USING (CountryID)
    UNION ALL
    SELECT 'loans', rc.LoanID, c.Region
    FROM loan_countries rc INNER JOIN countries c USING (CountryID)
),
stored AS (
    SELECT DISTINCT 'ventures' AS tbl, CAST(VentureID AS VARCHAR) AS id, Name AS region FROM venture_regions WHERE Name IS NOT NULL
    UNION
    SELECT 'loans', LoanID, Region FROM loans WHERE Region IS NOT NULL
),
derived AS (
    SELECT DISTINCT tbl, id, region FROM country_rows
),
base AS (
    SELECT 'ventures' AS tbl, CAST(VentureID AS VARCHAR) AS id FROM ventures
    UNION ALL
    SELECT 'loans', LoanID FROM loans
),
counts AS (
    SELECT b.tbl, b.id,
           (SELECT count(*) FROM venture_countries x WHERE b.tbl = 'ventures' AND CAST(x.VentureID AS VARCHAR) = b.id)
             + (SELECT count(*) FROM loan_countries x WHERE b.tbl = 'loans' AND x.LoanID = b.id) AS n_countries,
           (SELECT count(*) FROM stored s WHERE s.tbl = b.tbl AND s.id = b.id) AS n_s,
           (SELECT count(*) FROM derived d WHERE d.tbl = b.tbl AND d.id = b.id) AS n_d,
           (SELECT count(*) FROM stored s WHERE s.tbl = b.tbl AND s.id = b.id
              AND NOT EXISTS (SELECT 1 FROM derived d WHERE d.tbl = s.tbl AND d.id = s.id AND d.region = s.region)) AS s_only,
           (SELECT count(*) FROM derived d WHERE d.tbl = b.tbl AND d.id = b.id
              AND NOT EXISTS (SELECT 1 FROM stored s WHERE s.tbl = d.tbl AND s.id = d.id AND s.region = d.region)) AS d_only
    FROM base b
)
SELECT tbl,
       CASE n_countries WHEN 0 THEN 'none' WHEN 1 THEN 'one' ELSE 'several' END AS how_many,
       count(*) AS n,
       sum(CASE WHEN n_s > 0 AND n_d > 0 AND s_only = 0 AND d_only = 0 THEN 1 ELSE 0 END) AS exact,
       sum(CASE WHEN n_s > 0 AND n_d > 0 AND s_only = 0 AND d_only > 0 THEN 1 ELSE 0 END) AS partial,
       sum(CASE WHEN n_s > 0 AND n_d > 0 AND s_only = 0 THEN 0 ELSE 1 END) AS neither
FROM counts
GROUP BY 1, 2;
