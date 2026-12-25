SELECT d.DealID, m.Name, m.HoldsOn, date_diff('day', CAST(d.SignedOn AS DATE), CAST(d.DueOn AS DATE)) + 1,
(SELECT count(*) FROM range(0, date_diff('day', CAST(d.SignedOn AS DATE), CAST(d.DueOn AS DATE)) + 1) AS t(i) WHERE dayname(CAST(d.SignedOn AS DATE) + CAST(i AS INTEGER)) = m.HoldsOn) AS h
FROM deals d JOIN mechanisms m ON m.MechanismID = d.MechanismID WHERE m.HoldsOn IS NOT NULL ORDER BY h DESC, d.DealID;
