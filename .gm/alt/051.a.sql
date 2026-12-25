SELECT Name, (SELECT count(*) FROM guests g WHERE g.CharacterID = c.CharacterID), (SELECT count(*) FROM guests g WHERE g.CharacterID = c.CharacterID AND Invited <> 1),
  (SELECT coalesce(sum(BiscuitsTaken), 0) FROM guests g WHERE g.CharacterID = c.CharacterID) AS b, (SELECT count(*) FROM letters l WHERE l.WriterID = c.CharacterID)
FROM characters c ORDER BY b DESC, Name;
