-- Naive: no brackets, so AND is applied first and the Large ventures of every trade come in.
SELECT VentureRef, Ownership, Scale, HouseMoney
FROM ventures
WHERE Trade = 'Food' AND Ownership = 'Private' OR Scale = 'Large'
ORDER BY HouseMoney DESC, VentureRef;
