-- Naive: only the mechanisms that found a deal.
SELECT m.Name, m.Kind, count(*), max(d.Amount) FROM mechanisms m JOIN deals d ON d.MechanismID = m.MechanismID GROUP BY 1, 2 ORDER BY 3 DESC, 1;
