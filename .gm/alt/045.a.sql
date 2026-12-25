SELECT year(CAST(m.HeldOn AS DATE)) AS yr, count(*), sum(m.CupsServed), round(sum(m.CupsServed * p.SparksPerCup / 100.0), 2)
FROM meetings m ASOF JOIN tea_prices p ON m.HeldOn >= p.PricedFrom GROUP BY yr ORDER BY yr;
