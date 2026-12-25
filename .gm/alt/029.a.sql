-- Known-good alternative: the two sets of regions as sorted lists, compared whole.
WITH base AS (
    SELECT 'ventures' AS tbl, CAST(VentureID AS VARCHAR) AS id FROM ventures
    UNION ALL
    SELECT 'loans', LoanID FROM loans
),
country_rows AS (
    SELECT 'ventures' AS tbl, CAST(pc.VentureID AS VARCHAR) AS id, c.Region AS region
    FROM venture_countries pc JOIN countries c ON c.CountryID = pc.CountryID
    UNION ALL
    SELECT 'loans', rc.LoanID, c.Region
    FROM loan_countries rc JOIN countries c ON c.CountryID = rc.CountryID
),
listed AS (
    SELECT 'ventures' AS tbl, CAST(VentureID AS VARCHAR) AS id, count(*) AS n_countries FROM venture_countries GROUP BY VentureID
    UNION ALL
    SELECT 'loans', LoanID, count(*) FROM loan_countries GROUP BY LoanID
),
d AS (
    SELECT tbl, id, list_sort(list(DISTINCT region)) AS regions
    FROM country_rows GROUP BY tbl, id
),
stored_rows AS (
    SELECT 'ventures' AS tbl, CAST(VentureID AS VARCHAR) AS id, Name AS region FROM venture_regions
    UNION ALL
    SELECT 'loans', LoanID, Region FROM loans
),
s AS (
    SELECT tbl, id, list_sort(list(DISTINCT region)) AS regions
    FROM stored_rows WHERE region IS NOT NULL GROUP BY tbl, id
),
classified AS (
    SELECT b.tbl,
           CASE WHEN l.n_countries IS NULL THEN 'none' WHEN l.n_countries = 1 THEN 'one' ELSE 'several' END AS how_many,
           CASE WHEN s.regions IS NULL OR d.regions IS NULL THEN 'other'
                WHEN s.regions = d.regions THEN 'exact'
                WHEN list_has_all(d.regions, s.regions) AND len(d.regions) > len(s.regions) THEN 'partial'
                ELSE 'other' END AS verdict
    FROM base b
    LEFT JOIN listed l ON l.tbl = b.tbl AND l.id = b.id
    LEFT JOIN d ON d.tbl = b.tbl AND d.id = b.id
    LEFT JOIN s ON s.tbl = b.tbl AND s.id = b.id
)
SELECT tbl, how_many, count(*),
       count_if(verdict = 'exact'), count_if(verdict = 'partial'), count_if(verdict = 'other')
FROM classified
GROUP BY tbl, how_many;
