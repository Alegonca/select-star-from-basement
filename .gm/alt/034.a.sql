-- Known-good alternative: the trade repeated on both sides of the OR.
SELECT VentureRef, Ownership, Scale, HouseMoney
FROM ventures
WHERE (Trade = 'Food' AND Ownership = 'Private')
   OR (Trade = 'Food' AND Scale = 'Large')
ORDER BY HouseMoney DESC, VentureRef ASC;
