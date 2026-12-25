-- Naive: the WHERE removes the public ventures before grouping, so the meeting totals are private-only.
SELECT Meeting, count(*), count(*), sum(HouseMoney)
FROM ventures
WHERE Ownership = 'Private'
GROUP BY Meeting
HAVING count(*) >= 3
ORDER BY min(MeetingDate);
