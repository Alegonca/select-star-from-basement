-- Known-good alternative: stacked pairs; a value breaks the rule when its right-hand values are not all the same, or are missing only sometimes.
WITH pairs AS (
    SELECT 'ventures: Meeting -> MeetingDate' AS rule, CAST(Meeting AS VARCHAR) AS lhs, CAST(MeetingDate AS VARCHAR) AS rhs FROM ventures
    UNION ALL
    SELECT 'firms: Code2 -> Country' AS rule, CAST(Code2 AS VARCHAR) AS lhs, CAST(Country AS VARCHAR) AS rhs FROM firms
    UNION ALL
    SELECT 'venture_tags: Label -> TagID' AS rule, CAST(Label AS VARCHAR) AS lhs, CAST(TagID AS VARCHAR) AS rhs FROM venture_tags
    UNION ALL
    SELECT 'loans: PartnerID -> PartnerName' AS rule, CAST(PartnerID AS VARCHAR) AS lhs, CAST(PartnerName AS VARCHAR) AS rhs FROM loans
    UNION ALL
    SELECT 'loans: BatchNumber -> BatchDate' AS rule, CAST(BatchNumber AS VARCHAR) AS lhs, CAST(BatchDate AS VARCHAR) AS rhs FROM loans
    UNION ALL
    SELECT 'loans: RegionCode -> Region' AS rule, CAST(RegionCode AS VARCHAR) AS lhs, CAST(Region AS VARCHAR) AS rhs FROM loans
    UNION ALL
    SELECT 'loans: Region -> RegionCode' AS rule, CAST(Region AS VARCHAR) AS lhs, CAST(RegionCode AS VARCHAR) AS rhs FROM loans
    UNION ALL
    SELECT 'loans: AgreementRef -> AgreementType' AS rule, CAST(AgreementRef AS VARCHAR) AS lhs, CAST(AgreementType AS VARCHAR) AS rhs FROM loans
),
flagged AS (
    SELECT rule, lhs,
           CASE WHEN min(rhs) OVER w <> max(rhs) OVER w THEN 1
                WHEN count(rhs) OVER w > 0 AND count(rhs) OVER w < count(*) OVER w THEN 1
                ELSE 0 END AS breaks
    FROM pairs
    WHERE lhs IS NOT NULL
    WINDOW w AS (PARTITION BY rule, lhs)
)
SELECT rule,
       count(DISTINCT lhs),
       count(DISTINCT CASE WHEN breaks = 1 THEN lhs END),
       sum(breaks)
FROM flagged
GROUP BY rule;
