WITH b AS (SELECT DealID, sum(Quantity) AS q FROM repayments GROUP BY DealID)
SELECT m.Name, count(d.DealID), round(sum(d.Amount * (1 + ifnull(m.Rate, 0) * m.Years / 100)) / 1e6, 1), round(sum(ifnull(b.q, 0) * ifnull(m.WorthEach, 0)) / 1e6, 1),
round(100 * sum(ifnull(b.q, 0) * ifnull(m.WorthEach, 0)) / sum(d.Amount * (1 + ifnull(m.Rate, 0) * m.Years / 100)), 1) p
FROM deals d JOIN mechanisms m USING (MechanismID) LEFT JOIN b USING (DealID) WHERE m.Kind = 'Lending' AND d.DueOn <= '1986-12-31' GROUP BY m.Name ORDER BY p DESC, m.Name;
