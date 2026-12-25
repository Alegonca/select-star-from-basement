-- unordered
-- Trap: LIKE is case-sensitive. '%deluxe%' and '%Deluxe%' each find only the names typed that way; only a case-insensitive match finds them all.
SELECT
    Trade,
    count(*) AS ventures,
    count(*) FILTER (WHERE VentureName ILIKE '%deluxe%') AS deluxe_ventures,
    coalesce(sum(HouseMoney) FILTER (WHERE VentureName ILIKE '%deluxe%'), 0) AS deluxe_house_total
FROM ventures
GROUP BY Trade;
