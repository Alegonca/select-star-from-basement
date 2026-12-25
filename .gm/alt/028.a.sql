-- Known-good alternative: one SELECT per rule; a missing right-hand value gets a stand-in so it is counted.
SELECT 'ventures: Meeting -> MeetingDate' AS rule,
       count(*),
       count(*) FILTER (WHERE k > 1),
       coalesce(sum(n) FILTER (WHERE k > 1), 0)
FROM (SELECT Meeting, count(*) AS n, count(DISTINCT coalesce(CAST(MeetingDate AS VARCHAR), '<<nothing here>>')) AS k
      FROM ventures WHERE Meeting IS NOT NULL GROUP BY Meeting)
UNION ALL
SELECT 'firms: Code2 -> Country' AS rule,
       count(*),
       count(*) FILTER (WHERE k > 1),
       coalesce(sum(n) FILTER (WHERE k > 1), 0)
FROM (SELECT Code2, count(*) AS n, count(DISTINCT coalesce(CAST(Country AS VARCHAR), '<<nothing here>>')) AS k
      FROM firms WHERE Code2 IS NOT NULL GROUP BY Code2)
UNION ALL
SELECT 'venture_tags: Label -> TagID' AS rule,
       count(*),
       count(*) FILTER (WHERE k > 1),
       coalesce(sum(n) FILTER (WHERE k > 1), 0)
FROM (SELECT Label, count(*) AS n, count(DISTINCT coalesce(CAST(TagID AS VARCHAR), '<<nothing here>>')) AS k
      FROM venture_tags WHERE Label IS NOT NULL GROUP BY Label)
UNION ALL
SELECT 'loans: PartnerID -> PartnerName' AS rule,
       count(*),
       count(*) FILTER (WHERE k > 1),
       coalesce(sum(n) FILTER (WHERE k > 1), 0)
FROM (SELECT PartnerID, count(*) AS n, count(DISTINCT coalesce(CAST(PartnerName AS VARCHAR), '<<nothing here>>')) AS k
      FROM loans WHERE PartnerID IS NOT NULL GROUP BY PartnerID)
UNION ALL
SELECT 'loans: BatchNumber -> BatchDate' AS rule,
       count(*),
       count(*) FILTER (WHERE k > 1),
       coalesce(sum(n) FILTER (WHERE k > 1), 0)
FROM (SELECT BatchNumber, count(*) AS n, count(DISTINCT coalesce(CAST(BatchDate AS VARCHAR), '<<nothing here>>')) AS k
      FROM loans WHERE BatchNumber IS NOT NULL GROUP BY BatchNumber)
UNION ALL
SELECT 'loans: RegionCode -> Region' AS rule,
       count(*),
       count(*) FILTER (WHERE k > 1),
       coalesce(sum(n) FILTER (WHERE k > 1), 0)
FROM (SELECT RegionCode, count(*) AS n, count(DISTINCT coalesce(CAST(Region AS VARCHAR), '<<nothing here>>')) AS k
      FROM loans WHERE RegionCode IS NOT NULL GROUP BY RegionCode)
UNION ALL
SELECT 'loans: Region -> RegionCode' AS rule,
       count(*),
       count(*) FILTER (WHERE k > 1),
       coalesce(sum(n) FILTER (WHERE k > 1), 0)
FROM (SELECT Region, count(*) AS n, count(DISTINCT coalesce(CAST(RegionCode AS VARCHAR), '<<nothing here>>')) AS k
      FROM loans WHERE Region IS NOT NULL GROUP BY Region)
UNION ALL
SELECT 'loans: AgreementRef -> AgreementType' AS rule,
       count(*),
       count(*) FILTER (WHERE k > 1),
       coalesce(sum(n) FILTER (WHERE k > 1), 0)
FROM (SELECT AgreementRef, count(*) AS n, count(DISTINCT coalesce(CAST(AgreementType AS VARCHAR), '<<nothing here>>')) AS k
      FROM loans WHERE AgreementRef IS NOT NULL GROUP BY AgreementRef);
