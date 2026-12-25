-- Known-good alternative: the amount shown as a whole number of voltines.
SELECT CountryName, Region, CAST(HouseMoney AS BIGINT) AS total
FROM countries
WHERE HouseMoney > 0
ORDER BY HouseMoney, CountryName
LIMIT 5;
