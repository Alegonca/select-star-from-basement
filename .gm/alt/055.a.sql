SELECT v.VentureRef, max(v.HouseMoney), round(coalesce(sum(d.Amount), 0), 2), round(coalesce(sum(d.Amount), 0) - max(v.HouseMoney), 2)
FROM ventures v LEFT JOIN deals d ON d.VentureID = v.VentureID AND d.RenewsID IS NULL AND d.MechanismID NOT IN (SELECT MechanismID FROM mechanisms WHERE Kind = 'Promising')
GROUP BY v.VentureRef HAVING abs(coalesce(sum(d.Amount), 0) - max(v.HouseMoney)) > 1 ORDER BY v.VentureRef;
