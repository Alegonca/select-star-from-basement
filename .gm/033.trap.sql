-- Naive: smallest first with no filter, so the five rows are countries with no venture money at all.
SELECT CountryName, Region, HouseMoney
FROM countries
ORDER BY HouseMoney, CountryName
LIMIT 5;
