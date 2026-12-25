-- Shadow for 024. Meeting dates are plain days, and a copy of the records may hold no meeting on 1 January 1984 itself.
-- One whole meeting moves to that day. The reference's own output does not change.
-- say: Your query would lose a meeting held on 1 January 1984 itself.
UPDATE ventures SET MeetingDate = '1984-01-01' WHERE MeetingDate = (SELECT min(MeetingDate) FROM ventures WHERE MeetingDate > '1984-01-01');
