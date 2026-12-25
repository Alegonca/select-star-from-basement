-- unordered
-- Trap: count(DISTINCT ...) ignores NULLs, so a value that maps to one real value AND to a missing one looks consistent; and the rows where the left-hand column is itself missing form one big group that is not a value at all and must be left out.
WITH pairs AS (
    SELECT 'ventures: Meeting -> MeetingDate' AS rule, Meeting::VARCHAR AS lhs, MeetingDate::VARCHAR AS rhs FROM ventures
    UNION ALL
    SELECT 'firms: Code2 -> Country', Code2, Country FROM firms
    UNION ALL
    SELECT 'venture_tags: Label -> TagID', Label, TagID::VARCHAR FROM venture_tags
    UNION ALL
    SELECT 'loans: PartnerID -> PartnerName', PartnerID::VARCHAR, PartnerName FROM loans
    UNION ALL
    SELECT 'loans: BatchNumber -> BatchDate', BatchNumber::VARCHAR, BatchDate FROM loans
    UNION ALL
    SELECT 'loans: RegionCode -> Region', RegionCode, Region FROM loans
    UNION ALL
    SELECT 'loans: Region -> RegionCode', Region, RegionCode FROM loans
    UNION ALL
    SELECT 'loans: AgreementRef -> AgreementType', AgreementRef, AgreementType FROM loans
),
per_value AS (
    SELECT
        rule,
        lhs,
        count(*) AS n_rows,
        count(DISTINCT rhs) + max(CASE WHEN rhs IS NULL THEN 1 ELSE 0 END) AS n_rhs
    FROM pairs
    WHERE lhs IS NOT NULL
    GROUP BY rule, lhs
)
SELECT
    rule,
    count(*) AS lhs_values,
    count(*) FILTER (WHERE n_rhs > 1) AS breaking_values,
    coalesce(sum(n_rows) FILTER (WHERE n_rhs > 1), 0) AS rows_under_breaking_values
FROM per_value
GROUP BY rule;
