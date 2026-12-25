-- Naive: one big join, then group by year. Ventures and money are repeated once per country, and the running sum of yearly distinct countries re-counts returning countries.
WITH yearly AS (
    SELECT
        year(CAST(p.MeetingDate AS DATE)) AS yr,
        count(*) AS ventures,
        sum(p.HouseMoney) AS total,
        count(DISTINCT pc.CountryID) AS countries
    FROM ventures p
    JOIN venture_countries pc USING (VentureID)
    GROUP BY 1
)
SELECT
    yr,
    ventures,
    total,
    sum(total) OVER (ORDER BY yr) AS cum_total,
    countries,
    sum(countries) OVER (ORDER BY yr) AS cum_countries
FROM yearly
ORDER BY yr DESC;
