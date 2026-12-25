-- Shadow for 028. Where a rule is never broken, the rows under its breaking values are never counted.
-- One venture of a large meeting gets another date, and one firm of a well-represented country another spelling.
-- say: Your query would miscount the rows the day a rule that holds perfectly is broken once. An unbroken rule forgives a slip in how its rows are counted.
UPDATE ventures SET MeetingDate = '1986-11-30' WHERE VentureID = (SELECT min(VentureID) FROM ventures WHERE Meeting = (SELECT Meeting FROM ventures GROUP BY Meeting ORDER BY count(*) DESC, Meeting LIMIT 1));
UPDATE firms SET Country = upper(Country) WHERE FirmID = (SELECT min(FirmID) FROM firms WHERE Code2 = 'SE');
