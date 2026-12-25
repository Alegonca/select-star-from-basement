WITH per AS (SELECT m.Name, d.DealID, d.Amount + d.Amount * coalesce(m.Rate, 0) * m.Years / 100 AS owed,
(SELECT coalesce(sum(r.Quantity), 0) FROM repayments r WHERE r.DealID = d.DealID) * coalesce(m.WorthEach, 0) AS came
FROM mechanisms m JOIN deals d ON d.MechanismID = m.MechanismID WHERE m.Kind = 'Lending' AND CAST(d.DueOn AS DATE) < DATE '1987-01-01')
SELECT Name, count(*), round(sum(owed) / 1000000, 1), round(sum(came) / 1000000, 1), round(sum(came) / sum(owed) * 100, 1) AS p FROM per GROUP BY Name ORDER BY p DESC, Name;
