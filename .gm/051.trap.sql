-- Naive: join both lists at once.
SELECT c.Name, count(DISTINCT g.Meeting), count(DISTINCT g.Meeting) FILTER (WHERE g.Invited = 0), coalesce(sum(g.BiscuitsTaken), 0), count(DISTINCT l.LetterID)
FROM characters c LEFT JOIN guests g ON g.CharacterID = c.CharacterID LEFT JOIN letters l ON l.WriterID = c.CharacterID GROUP BY c.Name ORDER BY 4 DESC, 1;
