WITH many AS (SELECT DISTINCT a.VentureID FROM deals a JOIN deals b ON a.VentureID = b.VentureID AND a.MechanismID <> b.MechanismID)
SELECT v.Trade, count(*), count(m.VentureID), sum(CASE WHEN m.VentureID IS NOT NULL THEN v.HouseMoney END) FROM ventures v LEFT JOIN many m ON m.VentureID = v.VentureID GROUP BY v.Trade ORDER BY v.Trade;
