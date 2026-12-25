-- Naive: every deal counts as money.
WITH h AS (SELECT VentureID, sum(Amount) AS t FROM deals GROUP BY 1)
SELECT VentureRef, HouseMoney, round(t, 2), round(t - HouseMoney, 2) FROM ventures JOIN h USING (VentureID) WHERE abs(t - HouseMoney) > 1 ORDER BY 1;
