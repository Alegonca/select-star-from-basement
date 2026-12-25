-- Known-good alternative: the distinct pairs first (DISTINCT keeps a missing right-hand value as a pair of its own), then counted.
SELECT 'ventures: Meeting -> MeetingDate' AS rule,
       (SELECT count(DISTINCT Meeting) FROM ventures),
       (SELECT count(*) FROM (SELECT Meeting FROM (SELECT DISTINCT Meeting, MeetingDate FROM ventures WHERE Meeting IS NOT NULL) GROUP BY Meeting HAVING count(*) > 1)),
       (SELECT count(*) FROM ventures WHERE Meeting IN (SELECT Meeting FROM (SELECT DISTINCT Meeting, MeetingDate FROM ventures WHERE Meeting IS NOT NULL) GROUP BY Meeting HAVING count(*) > 1))
UNION ALL
SELECT 'firms: Code2 -> Country' AS rule,
       (SELECT count(DISTINCT Code2) FROM firms),
       (SELECT count(*) FROM (SELECT Code2 FROM (SELECT DISTINCT Code2, Country FROM firms WHERE Code2 IS NOT NULL) GROUP BY Code2 HAVING count(*) > 1)),
       (SELECT count(*) FROM firms WHERE Code2 IN (SELECT Code2 FROM (SELECT DISTINCT Code2, Country FROM firms WHERE Code2 IS NOT NULL) GROUP BY Code2 HAVING count(*) > 1))
UNION ALL
SELECT 'venture_tags: Label -> TagID' AS rule,
       (SELECT count(DISTINCT Label) FROM venture_tags),
       (SELECT count(*) FROM (SELECT Label FROM (SELECT DISTINCT Label, TagID FROM venture_tags WHERE Label IS NOT NULL) GROUP BY Label HAVING count(*) > 1)),
       (SELECT count(*) FROM venture_tags WHERE Label IN (SELECT Label FROM (SELECT DISTINCT Label, TagID FROM venture_tags WHERE Label IS NOT NULL) GROUP BY Label HAVING count(*) > 1))
UNION ALL
SELECT 'loans: PartnerID -> PartnerName' AS rule,
       (SELECT count(DISTINCT PartnerID) FROM loans),
       (SELECT count(*) FROM (SELECT PartnerID FROM (SELECT DISTINCT PartnerID, PartnerName FROM loans WHERE PartnerID IS NOT NULL) GROUP BY PartnerID HAVING count(*) > 1)),
       (SELECT count(*) FROM loans WHERE PartnerID IN (SELECT PartnerID FROM (SELECT DISTINCT PartnerID, PartnerName FROM loans WHERE PartnerID IS NOT NULL) GROUP BY PartnerID HAVING count(*) > 1))
UNION ALL
SELECT 'loans: BatchNumber -> BatchDate' AS rule,
       (SELECT count(DISTINCT BatchNumber) FROM loans),
       (SELECT count(*) FROM (SELECT BatchNumber FROM (SELECT DISTINCT BatchNumber, BatchDate FROM loans WHERE BatchNumber IS NOT NULL) GROUP BY BatchNumber HAVING count(*) > 1)),
       (SELECT count(*) FROM loans WHERE BatchNumber IN (SELECT BatchNumber FROM (SELECT DISTINCT BatchNumber, BatchDate FROM loans WHERE BatchNumber IS NOT NULL) GROUP BY BatchNumber HAVING count(*) > 1))
UNION ALL
SELECT 'loans: RegionCode -> Region' AS rule,
       (SELECT count(DISTINCT RegionCode) FROM loans),
       (SELECT count(*) FROM (SELECT RegionCode FROM (SELECT DISTINCT RegionCode, Region FROM loans WHERE RegionCode IS NOT NULL) GROUP BY RegionCode HAVING count(*) > 1)),
       (SELECT count(*) FROM loans WHERE RegionCode IN (SELECT RegionCode FROM (SELECT DISTINCT RegionCode, Region FROM loans WHERE RegionCode IS NOT NULL) GROUP BY RegionCode HAVING count(*) > 1))
UNION ALL
SELECT 'loans: Region -> RegionCode' AS rule,
       (SELECT count(DISTINCT Region) FROM loans),
       (SELECT count(*) FROM (SELECT Region FROM (SELECT DISTINCT Region, RegionCode FROM loans WHERE Region IS NOT NULL) GROUP BY Region HAVING count(*) > 1)),
       (SELECT count(*) FROM loans WHERE Region IN (SELECT Region FROM (SELECT DISTINCT Region, RegionCode FROM loans WHERE Region IS NOT NULL) GROUP BY Region HAVING count(*) > 1))
UNION ALL
SELECT 'loans: AgreementRef -> AgreementType' AS rule,
       (SELECT count(DISTINCT AgreementRef) FROM loans),
       (SELECT count(*) FROM (SELECT AgreementRef FROM (SELECT DISTINCT AgreementRef, AgreementType FROM loans WHERE AgreementRef IS NOT NULL) GROUP BY AgreementRef HAVING count(*) > 1)),
       (SELECT count(*) FROM loans WHERE AgreementRef IN (SELECT AgreementRef FROM (SELECT DISTINCT AgreementRef, AgreementType FROM loans WHERE AgreementRef IS NOT NULL) GROUP BY AgreementRef HAVING count(*) > 1));
