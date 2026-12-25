-- ordered
-- Trap: AND binds tighter than OR. Without brackets the test reads (Food AND Private) OR Large, which lets in every Large venture of any trade.
SELECT VentureRef, Ownership, Scale, HouseMoney
FROM ventures
WHERE Trade = 'Food'
  AND (Ownership = 'Private' OR Scale = 'Large')
ORDER BY HouseMoney DESC, VentureRef;
