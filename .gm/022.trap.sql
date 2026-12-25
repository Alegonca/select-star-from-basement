-- Naive: LIKE only matches the lower-case spelling.
SELECT Trade,
       count(*),
       sum(CASE WHEN VentureName LIKE '%deluxe%' THEN 1 ELSE 0 END),
       sum(CASE WHEN VentureName LIKE '%deluxe%' THEN HouseMoney ELSE 0 END)
FROM ventures
GROUP BY Trade;
