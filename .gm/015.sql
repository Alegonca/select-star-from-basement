-- ordered
-- Trap 1: fan-out. Joining ventures to their country lists before counting or summing repeats each multi-country venture once per country.
-- Trap 2: cumulative distinct. A running sum of "distinct countries per year" counts a country again every year it reappears; reach needs each country's first year only.
WITH yearly AS (
    SELECT
        year(CAST(MeetingDate AS DATE)) AS yr,
        count(*) AS ventures,
        sum(HouseMoney) AS total
    FROM ventures
    GROUP BY 1
),
first_seen AS (
    SELECT
        pc.CountryID,
        min(year(CAST(p.MeetingDate AS DATE))) AS yr
    FROM venture_countries pc
    JOIN ventures p USING (VentureID)
    GROUP BY 1
),
debuts AS (
    SELECT yr, count(*) AS new_countries
    FROM first_seen
    GROUP BY 1
)
SELECT
    y.yr,
    y.ventures,
    y.total,
    sum(y.total) OVER (ORDER BY y.yr) AS cum_total,
    coalesce(d.new_countries, 0) AS new_countries,
    sum(coalesce(d.new_countries, 0)) OVER (ORDER BY y.yr) AS cum_countries
FROM yearly y
LEFT JOIN debuts d USING (yr)
ORDER BY y.yr DESC;
