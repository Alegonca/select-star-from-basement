-- Naive: two self joins, so every line stops at three.
SELECT a.DealID, v.VentureName, 3, x.Name, z.Name, c.SignedOn FROM deals a JOIN deals b ON b.RenewsID = a.DealID JOIN deals c ON c.RenewsID = b.DealID
JOIN ventures v ON v.VentureID = a.VentureID JOIN mechanisms x ON x.MechanismID = a.MechanismID JOIN mechanisms z ON z.MechanismID = c.MechanismID WHERE a.RenewsID IS NULL ORDER BY 3 DESC, 1;
