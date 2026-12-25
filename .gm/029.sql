-- unordered
-- Trap: "the stored region matches one of its countries" is not "the stored regions are the regions of its countries". A set comparison has to hold in both directions; a join that finds one matching country calls the multi-region loans a perfect copy. (Second catch: a row with nothing on one side, no stored region or no country that has a region, matches nothing and must still be counted, under the number of countries it lists.)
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
n_countries AS (
    -- counted on the lists themselves: a listed country that is not in countries is still listed
    SELECT 'ventures' AS tbl, VentureID::VARCHAR AS id, count(*) AS n FROM venture_countries GROUP BY VentureID
    UNION ALL
    SELECT 'loans', LoanID, count(*) FROM loan_countries GROUP BY LoanID
),
derived AS (
    SELECT DISTINCT tbl, id, region FROM country_rows
),
stored AS (
    SELECT DISTINCT 'ventures' AS tbl, VentureID::VARCHAR AS id, Name AS region
    FROM venture_regions WHERE Name IS NOT NULL
    UNION ALL
    SELECT 'loans', LoanID, Region FROM loans WHERE Region IS NOT NULL
),
compared AS (
    SELECT
        coalesce(s.tbl, d.tbl) AS tbl,
        coalesce(s.id, d.id) AS id,
        count(s.region) AS n_stored,
        count(d.region) AS n_derived,
        count(*) FILTER (WHERE s.region IS NOT NULL AND d.region IS NOT NULL) AS n_common
    FROM stored s
    FULL JOIN derived d ON d.tbl = s.tbl AND d.id = s.id AND d.region = s.region
    GROUP BY 1, 2
),
classified AS (
    SELECT
        b.tbl,
        CASE WHEN n.n IS NULL THEN 'none' WHEN n.n = 1 THEN 'one' ELSE 'several' END AS countries,
        CASE
            WHEN coalesce(c.n_stored, 0) = 0 OR coalesce(c.n_derived, 0) = 0 THEN 'other'
            WHEN c.n_common = c.n_stored AND c.n_common = c.n_derived THEN 'exact'
            WHEN c.n_common = c.n_stored AND c.n_derived > c.n_common THEN 'partial'
            ELSE 'other'
        END AS verdict
    FROM base b
    LEFT JOIN n_countries n ON n.tbl = b.tbl AND n.id = b.id
    LEFT JOIN compared c ON c.tbl = b.tbl AND c.id = b.id
)
SELECT
    tbl,
    countries,
    count(*) AS n_rows,
    count(*) FILTER (WHERE verdict = 'exact') AS exact,
    count(*) FILTER (WHERE verdict = 'partial') AS partial,
    count(*) FILTER (WHERE verdict = 'other') AS other
FROM classified
GROUP BY tbl, countries;
