WITH t AS (SELECT v.VentureRef, v.HouseMoney, sum(CASE WHEN m.Kind = 'Promising' OR d.RenewsID IS NOT NULL OR d.DealID IS NULL THEN 0 ELSE d.Amount END) AS h
FROM ventures v LEFT JOIN deals d ON d.VentureID = v.VentureID LEFT JOIN mechanisms m ON m.MechanismID = d.MechanismID GROUP BY 1, 2)
SELECT VentureRef, round(HouseMoney, 2), round(h, 2), round(h - HouseMoney, 2) FROM t WHERE abs(h - HouseMoney) > 1 ORDER BY 1;
