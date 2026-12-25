SELECT Trade, count(*), sum(CASE WHEN n > 1 THEN 1 ELSE 0 END), sum(CASE WHEN n > 1 THEN HouseMoney ELSE 0 END)
FROM (SELECT v.Trade, v.HouseMoney, (SELECT count(DISTINCT MechanismID) FROM deals d WHERE d.VentureID = v.VentureID) AS n FROM ventures v) GROUP BY Trade ORDER BY Trade;
