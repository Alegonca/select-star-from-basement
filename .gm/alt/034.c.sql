-- Known-good alternative: two lists merged, duplicates removed by UNION.
SELECT VentureRef, Ownership, Scale, HouseMoney
FROM ventures WHERE Trade = 'Food' AND Ownership = 'Private'
UNION
SELECT VentureRef, Ownership, Scale, HouseMoney
FROM ventures WHERE Trade = 'Food' AND Scale = 'Large'
ORDER BY HouseMoney DESC, VentureRef;
