WITH cal AS (SELECT CAST(unnest(generate_series(DATE '1975-01-01', DATE '1995-12-31', INTERVAL 1 DAY)) AS DATE) AS day)
SELECT d.DealID, m.Name, m.HoldsOn, count(*), sum(CASE WHEN strftime(day, '%A') = m.HoldsOn THEN 1 ELSE 0 END) AS h
FROM deals d JOIN mechanisms m USING (MechanismID) JOIN cal ON cal.day BETWEEN CAST(d.SignedOn AS DATE) AND CAST(d.DueOn AS DATE) WHERE m.HoldsOn IS NOT NULL GROUP BY 1, 2, 3 ORDER BY h DESC, 1;
