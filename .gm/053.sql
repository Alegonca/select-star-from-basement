-- ordered
-- Trap: an inner join drops the mechanisms never used; count(*) after a left join gives them 1.
SELECT m.Name, m.Kind, count(d.DealID) AS deals, max(d.Amount) AS largest
FROM mechanisms m
LEFT JOIN deals d ON d.MechanismID = m.MechanismID
GROUP BY m.MechanismID, m.Name, m.Kind
ORDER BY deals DESC, m.Name;
