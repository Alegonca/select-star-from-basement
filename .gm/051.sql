-- ordered
-- Trap: guests and letters both hang off a character, so a direct join multiplies; inner joins drop those with no meetings or no letters.
WITH came AS (
    SELECT CharacterID, count(*) AS n, count(*) FILTER (WHERE Invited = 0) AS uninvited, sum(BiscuitsTaken) AS biscuits
    FROM guests GROUP BY CharacterID
), wrote AS (
    SELECT WriterID, count(*) AS n FROM letters GROUP BY WriterID
)
SELECT c.Name, coalesce(g.n, 0) AS meetings, coalesce(g.uninvited, 0) AS uninvited, coalesce(g.biscuits, 0) AS biscuits, coalesce(w.n, 0) AS letters
FROM characters c
LEFT JOIN came g ON g.CharacterID = c.CharacterID
LEFT JOIN wrote w ON w.WriterID = c.CharacterID
ORDER BY biscuits DESC, c.Name;
