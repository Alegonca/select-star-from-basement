-- ordered
-- Trap: PricedFrom <= HeldOn matches every earlier price as well; matching on the year misses mid-year changes. Prices are in sparks.
WITH prices AS (
    SELECT PricedFrom, lead(PricedFrom) OVER (ORDER BY PricedFrom) AS until, SparksPerCup FROM tea_prices
)
SELECT CAST(substr(m.HeldOn, 1, 4) AS INTEGER) AS yr, count(*) AS meetings, sum(m.CupsServed) AS cups,
       round(sum(m.CupsServed * p.SparksPerCup) / 100.0, 2) AS cost
FROM meetings m
JOIN prices p ON m.HeldOn >= p.PricedFrom AND (m.HeldOn < p.until OR p.until IS NULL)
GROUP BY yr
ORDER BY yr;
