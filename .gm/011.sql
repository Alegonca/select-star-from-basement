-- ordered
-- Trap: ties. ROW_NUMBER (or LIMIT) drops one of two ventures tied at the cutoff and never shows a shared rank; DENSE_RANK does not skip after a tie and lets a fourth-placed venture in.
WITH ranked AS (
    SELECT
        Trade,
        Ownership,
        VentureRef,
        HouseMoney,
        rank() OVER (PARTITION BY Trade, Ownership ORDER BY HouseMoney DESC) AS rk
    FROM ventures
)
SELECT Trade, Ownership, rk, VentureRef, HouseMoney
FROM ranked
WHERE rk <= 3
ORDER BY Trade, Ownership, rk, VentureRef;
