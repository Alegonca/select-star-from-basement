-- ordered
-- Trap: zero is not a small amount. Sorting smallest first without a filter fills the rows with countries that show 0, which is no venture money at all. Second catch: countries can tie inside the five, so the stated tie-break is needed.
SELECT CountryName, Region, HouseMoney
FROM countries
WHERE HouseMoney > 0
ORDER BY HouseMoney, CountryName
LIMIT 5;
