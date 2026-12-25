-- ordered
-- Trap: dividing the length by seven; leaving out the last day.
WITH days AS (
    SELECT d.DealID, m.Name, m.HoldsOn,
           unnest(generate_series(CAST(d.SignedOn AS DATE), CAST(d.DueOn AS DATE), INTERVAL 1 DAY)) AS day
    FROM deals d
    JOIN mechanisms m ON m.MechanismID = d.MechanismID
    WHERE m.HoldsOn IS NOT NULL
)
SELECT DealID, Name, HoldsOn, count(*) AS runs, count(*) FILTER (WHERE dayname(day) = HoldsOn) AS holds
FROM days
GROUP BY DealID, Name, HoldsOn
ORDER BY holds DESC, DealID;
