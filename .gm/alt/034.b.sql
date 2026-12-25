-- Known-good alternative: the either-or as a list of ids.
SELECT VentureRef, Ownership, Scale, HouseMoney
FROM ventures
WHERE Trade = 'Food'
  AND VentureID IN (
      SELECT VentureID FROM ventures WHERE Ownership = 'Private'
      UNION
      SELECT VentureID FROM ventures WHERE Scale = 'Large'
  )
ORDER BY 4 DESC, 1;
