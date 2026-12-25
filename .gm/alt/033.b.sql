-- Known-good alternative: numbered rows instead of LIMIT.
SELECT CountryName, Region, HouseMoney
FROM (
    SELECT *, row_number() OVER (ORDER BY HouseMoney, CountryName) AS rn
    FROM countries
    WHERE HouseMoney > 0
)
WHERE rn <= 5
ORDER BY rn;
