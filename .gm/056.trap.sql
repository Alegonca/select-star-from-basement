-- Naive: the debt comes along once per repayment.
SELECT m.Name, count(DISTINCT d.DealID), round(sum(d.Amount * (1 + coalesce(m.Rate, 0) / 100 * m.Years)) / 1e6, 1), round(sum(coalesce(r.Quantity * m.WorthEach, 0)) / 1e6, 1),
       round(100 * sum(coalesce(r.Quantity * m.WorthEach, 0)) / sum(d.Amount * (1 + coalesce(m.Rate, 0) / 100 * m.Years)), 1) AS p
FROM deals d JOIN mechanisms m USING (MechanismID) LEFT JOIN repayments r USING (DealID) WHERE m.Kind = 'Lending' AND d.DueOn <= '1986-12-31' GROUP BY 1 ORDER BY p DESC, 1;
