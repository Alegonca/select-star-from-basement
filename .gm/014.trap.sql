-- Naive: running total ordered by meeting date only. All ventures of one meeting are peers and share the meeting's closing total, so the "first venture past the line" is just the first reference of that meeting, with the wrong total.
WITH running AS (
    SELECT
        VentureRef,
        MeetingDate,
        sum(HouseMoney) OVER (ORDER BY MeetingDate) AS cum
    FROM ventures
),
hits AS (
    SELECT
        *,
        row_number() OVER (PARTITION BY floor(cum / 5e9) ORDER BY MeetingDate, VentureRef) AS rn
    FROM running
    WHERE cum >= 5e9
)
SELECT floor(cum / 5e9) * 5 AS milestone_bn, VentureRef, MeetingDate, cum
FROM hits
WHERE rn = 1
ORDER BY milestone_bn DESC;
