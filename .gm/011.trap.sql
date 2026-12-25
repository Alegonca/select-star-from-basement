-- Naive: ROW_NUMBER hands out 1, 2, 3 even when amounts tie, so a tied venture is cut and no rank is shared.
WITH ranked AS (
    SELECT
        Trade,
        Ownership,
        VentureRef,
        HouseMoney,
        row_number() OVER (PARTITION BY Trade, Ownership ORDER BY HouseMoney DESC) AS rk
    FROM ventures
)
SELECT Trade, Ownership, rk, VentureRef, HouseMoney
FROM ranked
WHERE rk <= 3
ORDER BY Trade, Ownership, rk, VentureRef;
