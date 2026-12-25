-- ordered
-- Trap: a firm can have several ventures approved at the same meeting; unless firm-meeting pairs are collapsed first, the row-number trick breaks every run. Second catch: the numbers in the meeting labels skip, so runs must be measured on the sequence of meetings that exist, not on the number in the label.
WITH meetings AS (
    SELECT Meeting, row_number() OVER (ORDER BY min(MeetingDate)) AS seq
    FROM ventures
    GROUP BY Meeting
),
entity_meetings AS (
    SELECT
        p.LeadFirm,
        m.Meeting,
        m.seq,
        count(*) AS ventures,
        sum(p.HouseMoney) AS house_total
    FROM ventures p
    JOIN meetings m USING (Meeting)
    GROUP BY p.LeadFirm, m.Meeting, m.seq
),
islands AS (
    SELECT *, seq - row_number() OVER (PARTITION BY LeadFirm ORDER BY seq) AS island
    FROM entity_meetings
)
SELECT
    LeadFirm,
    arg_min(Meeting, seq) AS first_meeting,
    arg_max(Meeting, seq) AS last_meeting,
    count(*) AS meetings,
    sum(ventures) AS ventures,
    sum(house_total) AS house_total
FROM islands
GROUP BY LeadFirm, island
HAVING count(*) >= 3
ORDER BY meetings DESC, LeadFirm, min(seq) DESC;
