WITH RECURSIVE up AS (
SELECT d.DealID AS last_deal, d.DealID, d.RenewsID, 1 AS n FROM deals d WHERE NOT EXISTS (SELECT 1 FROM deals x WHERE x.RenewsID = d.DealID)
UNION ALL SELECT u.last_deal, d.DealID, d.RenewsID, n + 1 FROM up u JOIN deals d ON d.DealID = u.RenewsID)
SELECT u.DealID, v.VentureName, u.n, m1.Name, m2.Name, z.SignedOn FROM up u JOIN deals a ON a.DealID = u.DealID JOIN deals z ON z.DealID = u.last_deal
JOIN ventures v ON v.VentureID = a.VentureID JOIN mechanisms m1 ON m1.MechanismID = a.MechanismID JOIN mechanisms m2 ON m2.MechanismID = z.MechanismID
WHERE u.RenewsID IS NULL AND u.n > 2 ORDER BY u.n DESC, u.DealID;
