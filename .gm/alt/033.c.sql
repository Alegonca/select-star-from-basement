-- Known-good alternative: the funded countries named in a CTE first.
WITH funded AS (
    SELECT CountryName AS name, Region AS region, HouseMoney AS total
    FROM countries
    WHERE NOT HouseMoney = 0.0
)
SELECT name, region, total
FROM funded
ORDER BY total ASC, name ASC
LIMIT 5;
