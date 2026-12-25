-- Naive: start from the firm list, compare without handling the missing side.
SELECT e.ShortName,
       e.Approved AS published_ventures,
       count(pe.VentureID) AS listed_ventures,
       e.HouseMoney AS published_money,
       sum(p.HouseMoney) AS listed_money,
       e.HouseMoney - sum(p.HouseMoney) AS gap_money
FROM firms e
LEFT JOIN venture_firms pe ON pe.FirmID = e.FirmID
LEFT JOIN ventures p ON p.VentureID = pe.VentureID
GROUP BY e.ShortName, e.Approved, e.HouseMoney
HAVING e.Approved <> count(pe.VentureID)
    OR abs(e.HouseMoney - sum(p.HouseMoney)) > 1
ORDER BY abs(gap_money) DESC, e.ShortName;
