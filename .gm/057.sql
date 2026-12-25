-- ordered
-- Trap: a fixed number of self joins cuts the longer lines short and gives them the wrong ending.
WITH RECURSIVE line AS (
    SELECT DealID AS first_deal, MechanismID AS first_way, VentureID, DealID, MechanismID, SignedOn, 1 AS step
    FROM deals
    WHERE RenewsID IS NULL
    UNION ALL
    SELECT l.first_deal, l.first_way, l.VentureID, d.DealID, d.MechanismID, d.SignedOn, l.step + 1
    FROM line l
    JOIN deals d ON d.RenewsID = l.DealID
), ended AS (
    SELECT *, row_number() OVER (PARTITION BY first_deal ORDER BY step DESC) AS from_end
    FROM line
)
SELECT e.first_deal, v.VentureName, e.step AS deals, a.Name AS began_as, b.Name AS ended_as, e.SignedOn AS last_signed
FROM ended e
JOIN ventures v ON v.VentureID = e.VentureID
JOIN mechanisms a ON a.MechanismID = e.first_way
JOIN mechanisms b ON b.MechanismID = e.MechanismID
WHERE e.from_end = 1 AND e.step >= 3
ORDER BY deals DESC, e.first_deal;
