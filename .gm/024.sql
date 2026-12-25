-- ordered
-- Trap: a WHERE condition on the outer-joined side turns a LEFT JOIN into an INNER JOIN. Filtering on the meeting date after the join removes every island with no venture since 1984 (and shrinks the all-time count to recent ventures only). The date test has to live in the join condition or inside the aggregate.
SELECT
    c.CountryName,
    count(p.VentureID) AS all_time,
    count(p.VentureID) FILTER (WHERE p.MeetingDate >= '1984-01-01') AS since_1984
FROM countries c
LEFT JOIN venture_countries pc ON pc.CountryID = c.CountryID
LEFT JOIN ventures p ON p.VentureID = pc.VentureID
WHERE c.Island = 1
GROUP BY c.CountryID, c.CountryName
ORDER BY since_1984 DESC, all_time DESC, c.CountryName;
