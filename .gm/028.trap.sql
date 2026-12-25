-- Naive: groups by the left-hand column and counts distinct right-hand values. The missing right-hand values are not counted, and the group of rows with no left-hand value is counted as if it were a value.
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
    SELECT rule, lhs, count(*) AS n_rows, count(DISTINCT rhs) AS n_rhs
    FROM pairs
    GROUP BY rule, lhs
)
SELECT
    rule,
    count(*) AS lhs_values,
    count(*) FILTER (WHERE n_rhs > 1) AS breaking_values,
    coalesce(sum(n_rows) FILTER (WHERE n_rhs > 1), 0) AS rows_under_breaking_values
FROM per_value
GROUP BY rule;
