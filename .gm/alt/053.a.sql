WITH n AS (SELECT MechanismID, count(*) AS k, max(Amount) AS top FROM deals GROUP BY 1)
SELECT Name, Kind, coalesce(k, 0), top FROM mechanisms LEFT JOIN n USING (MechanismID) ORDER BY 3 DESC, 1;
