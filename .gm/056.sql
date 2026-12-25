-- ordered
-- Trap: joining repayments repeats each deal's amount; a NULL rate loses the handshakes; quantities are not voltines.
WITH due AS (
    SELECT d.DealID, m.Name, d.Amount * (1 + coalesce(m.Rate, 0) / 100.0 * m.Years) AS owed
    FROM deals d
    JOIN mechanisms m ON m.MechanismID = d.MechanismID
    WHERE m.Kind = 'Lending' AND d.DueOn <= '1986-12-31'
), back AS (
    SELECT r.DealID, sum(r.Quantity * coalesce(m.WorthEach, 0)) AS came
    FROM repayments r
    JOIN deals d ON d.DealID = r.DealID
    JOIN mechanisms m ON m.MechanismID = d.MechanismID
    GROUP BY r.DealID
)
SELECT due.Name,
       count(*) AS deals,
       round(sum(due.owed) / 1e6, 1) AS due_millions,
       round(sum(coalesce(back.came, 0)) / 1e6, 1) AS back_millions,
       round(100.0 * sum(coalesce(back.came, 0)) / sum(due.owed), 1) AS percent_back
FROM due
LEFT JOIN back ON back.DealID = due.DealID
GROUP BY due.Name
ORDER BY percent_back DESC, due.Name;
