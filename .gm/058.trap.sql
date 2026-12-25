-- Naive: a seventh of the days.
SELECT DealID, Name, HoldsOn, CAST(DueOn AS DATE) - CAST(SignedOn AS DATE) + 1 AS n, (CAST(DueOn AS DATE) - CAST(SignedOn AS DATE) + 1) // 7 AS h
FROM deals JOIN mechanisms USING (MechanismID) WHERE HoldsOn IS NOT NULL ORDER BY h DESC, 1;
