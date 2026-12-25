-- Naive: the house money comes along once per deal.
WITH w AS (SELECT VentureID FROM deals GROUP BY 1 HAVING count(DISTINCT MechanismID) > 1)
SELECT v.Trade, (SELECT count(*) FROM ventures x WHERE x.Trade = v.Trade), count(DISTINCT v.VentureID), sum(v.HouseMoney)
FROM ventures v JOIN deals d USING (VentureID) WHERE v.VentureID IN (SELECT VentureID FROM w) GROUP BY v.Trade ORDER BY v.Trade;
