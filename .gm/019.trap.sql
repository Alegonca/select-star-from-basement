-- Naive islands: numbers the venture rows directly, so two ventures at one meeting break the run (and count as two meetings).
WITH meetings AS (
    SELECT Meeting, row_number() OVER (ORDER BY min(MeetingDate)) AS seq
    FROM ventures
    GROUP BY Meeting
),
islands AS (
    SELECT p.LeadFirm, p.Meeting, m.seq, p.HouseMoney,
           m.seq - row_number() OVER (PARTITION BY p.LeadFirm ORDER BY m.seq) AS island
    FROM ventures p
    JOIN meetings m USING (Meeting)
)
SELECT
    LeadFirm,
    arg_min(Meeting, seq),
    arg_max(Meeting, seq),
    count(*) AS meetings,
    count(*) AS ventures,
    sum(HouseMoney)
FROM islands
GROUP BY LeadFirm, island
HAVING count(*) >= 3
ORDER BY meetings DESC, LeadFirm, min(seq) DESC;
