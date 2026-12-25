-- Known-good alternative: each table on its own, regions glued into one sorted text, the third column by subtraction.
WITH p_derived AS (
    SELECT pc.VentureID AS id, count(*) AS n_countries,
           string_agg(DISTINCT c.Region, ' | ' ORDER BY c.Region) AS regions, count(DISTINCT c.Region) AS k
    FROM venture_countries pc LEFT JOIN countries c ON pc.CountryID = c.CountryID
    GROUP BY pc.VentureID
),
p_stored AS (
    SELECT VentureID AS id, string_agg(DISTINCT Name, ' | ' ORDER BY Name) AS regions, count(DISTINCT Name) AS k
    FROM venture_regions WHERE Name IS NOT NULL
    GROUP BY VentureID
),
p_overlap AS (
    SELECT pr.VentureID AS id, count(DISTINCT pr.Name) AS k
    FROM venture_regions pr
    WHERE pr.Name IN (SELECT c.Region FROM venture_countries pc JOIN countries c ON pc.CountryID = c.CountryID WHERE pc.VentureID = pr.VentureID)
    GROUP BY pr.VentureID
),
p AS (
    SELECT 'ventures' AS tbl, coalesce(d.n_countries, 0) AS n_countries,
           CASE WHEN s.regions = d.regions THEN 1 ELSE 0 END AS exact,
           CASE WHEN s.k > 0 AND coalesce(o.k, 0) = s.k AND d.k > s.k THEN 1 ELSE 0 END AS partial
    FROM ventures x
    LEFT JOIN p_derived d ON d.id = x.VentureID
    LEFT JOIN p_stored s ON s.id = x.VentureID
    LEFT JOIN p_overlap o ON o.id = x.VentureID
),
r_derived AS (
    SELECT rc.LoanID AS id, count(*) AS n_countries,
           count(DISTINCT c.Region) AS k
    FROM loan_countries rc LEFT JOIN countries c ON rc.CountryID = c.CountryID
    GROUP BY rc.LoanID
),
r AS (
    SELECT 'loans' AS tbl, coalesce(d.n_countries, 0) AS n_countries,
           CASE WHEN x.Region IS NOT NULL AND d.k = 1 AND hit.n > 0 THEN 1 ELSE 0 END AS exact,
           CASE WHEN x.Region IS NOT NULL AND d.k > 1 AND hit.n > 0 THEN 1 ELSE 0 END AS partial
    FROM loans x
    LEFT JOIN r_derived d ON d.id = x.LoanID
    LEFT JOIN LATERAL (
        SELECT count(*) AS n
        FROM loan_countries rc JOIN countries c ON rc.CountryID = c.CountryID
        WHERE rc.LoanID = x.LoanID AND c.Region = x.Region
    ) hit ON true
),
both_tables AS (
    SELECT * FROM p
    UNION ALL
    SELECT * FROM r
)
SELECT tbl,
       CASE WHEN n_countries = 0 THEN 'none' WHEN n_countries = 1 THEN 'one' ELSE 'several' END AS how_many,
       count(*),
       sum(exact),
       sum(partial),
       count(*) - sum(exact) - sum(partial)
FROM both_tables
GROUP BY ALL;
