-- unordered
-- Trap: some firms list several sizes in one text value ('Medium, Small'); they must be split and counted under each size, and the pieces trimmed (' Small' is not 'Small').
WITH entity_size AS (
    SELECT
        FirmID,
        trim(unnest(string_split(Size, ','))) AS size,
        RiskClass
    FROM firms
    WHERE Size IS NOT NULL
)
SELECT
    size,
    count(*) AS firms,
    count(*) FILTER (WHERE RiskClass LIKE 'Bold%') AS category_a,
    count(*) FILTER (WHERE RiskClass LIKE 'Fair%') AS category_b,
    count(*) FILTER (WHERE RiskClass LIKE 'Mild%') AS category_c,
    count(*) FILTER (WHERE RiskClass LIKE 'Punt%') AS intermediation_only
FROM entity_size
GROUP BY size;
