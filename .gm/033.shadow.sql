-- Shadows for 033.
-- First: the same records, shelved in the opposite order, so a tie the query does not break comes out the other way round.
-- say (order): It comes out right only because of the order the rows happen to be stored in. Two countries show the same amount, and nothing in your query decides between them.
CREATE OR REPLACE TABLE countries AS SELECT * FROM countries ORDER BY CountryName DESC;
-- Second: where the smallest amount that is not 0 is a large one, the line between nothing and something can sit anywhere below it.
-- say: Your query would drop a country whose money is tiny and still not 0.
UPDATE countries SET HouseMoney = 1, TotalMoney = 1, Approved = 1 WHERE CountryName = 'Chromara';
