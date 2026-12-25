-- ordered
-- Trap: window frame with tied ORDER BY keys. Many ventures share a meeting date; SUM() OVER (ORDER BY MeetingDate) uses the default RANGE frame, so every venture of a meeting gets the meeting's closing total. Needs a unique order (date, reference) and a row-by-row running total.
WITH running AS (
    SELECT
        VentureRef,
        MeetingDate,
        sum(HouseMoney) OVER (
            ORDER BY MeetingDate, VentureRef
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cum
    FROM ventures
),
steps AS (
    SELECT
        *,
        coalesce(lag(cum) OVER (ORDER BY MeetingDate, VentureRef), 0) AS cum_before
    FROM running
)
SELECT
    floor(cum / 5e9) * 5 AS milestone_bn,
    VentureRef,
    MeetingDate,
    cum
FROM steps
WHERE floor(cum / 5e9) > floor(cum_before / 5e9)
ORDER BY milestone_bn DESC;
