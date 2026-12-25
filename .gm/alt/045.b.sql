WITH priced AS (SELECT m.HeldOn, m.CupsServed, (SELECT p.SparksPerCup FROM tea_prices p WHERE p.PricedFrom <= m.HeldOn ORDER BY p.PricedFrom DESC LIMIT 1) AS s FROM meetings m)
SELECT CAST(substr(HeldOn, 1, 4) AS INTEGER) y, count(*), sum(CupsServed), round(sum(CupsServed * s) / 100.0, 2) FROM priced GROUP BY y ORDER BY y;
