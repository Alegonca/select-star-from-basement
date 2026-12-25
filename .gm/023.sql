-- ordered
-- Trap: WHERE vs HAVING. Filtering to private rows in WHERE picks the right meetings but throws away their public ventures before anything is counted, so the "whole meeting" columns only show the private part. The condition is on the group, so it belongs in HAVING.
SELECT
    Meeting,
    count(*) AS ventures,
    count(*) FILTER (WHERE Ownership = 'Private') AS private_ventures,
    sum(HouseMoney) AS house_total
FROM ventures
GROUP BY Meeting
HAVING count(*) FILTER (WHERE Ownership = 'Private') >= 3
ORDER BY min(MeetingDate);
