-- Known-good alternative: positions instead of names in the sort.
SELECT CountryName, Region, HouseMoney
FROM countries
WHERE HouseMoney <> 0
ORDER BY 3 ASC, 1 ASC
LIMIT 5;
