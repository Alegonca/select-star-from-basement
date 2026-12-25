WITH RECURSIVE l AS (SELECT DealID AS f, DealID AS d, 1 AS n FROM deals WHERE RenewsID IS NULL UNION ALL SELECT f, x.DealID, n + 1 FROM l JOIN deals x ON x.RenewsID = l.d),
g AS (SELECT f, max(n) AS n, arg_max(d, n) AS z FROM l GROUP BY f HAVING max(n) >= 3)
SELECT g.f, v.VentureName, g.n, ma.Name, mz.Name, z.SignedOn FROM g JOIN deals a ON a.DealID = g.f JOIN deals z ON z.DealID = g.z JOIN ventures v ON v.VentureID = a.VentureID
JOIN mechanisms ma ON ma.MechanismID = a.MechanismID JOIN mechanisms mz ON mz.MechanismID = z.MechanismID ORDER BY 3 DESC, 1;
