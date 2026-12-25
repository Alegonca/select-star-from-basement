WITH per AS (
  SELECT year(CAST(HeldOn AS DATE)) AS yr, CupsServed,
         (SELECT count(*) FROM ventures v WHERE v.Meeting = m.Meeting) AS n,
         (SELECT count(*) FROM votes b JOIN ventures v ON v.VentureID = b.VentureID WHERE v.Meeting = m.Meeting AND b.Vote = 'Against') AS no
  FROM meetings m)
SELECT yr, count(*), sum(CupsServed), sum(n), sum(no) FROM per GROUP BY yr ORDER BY yr;
