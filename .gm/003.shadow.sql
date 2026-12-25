-- Shadow for 003. A copy of the records may hold no loan approved on the last day of one of the periods, and a slip on that cut-off then goes unseen.
-- The loan moved here is the one with no submission date, so no average moves. The date keeps whatever comes after its tenth character in this copy of the records.
-- say: Your query would misfile a loan approved on the last day of a period. Not every copy of the records holds such a loan at each cut-off, so the slip can pass unseen.
UPDATE loans SET ApprovedOn = '1983-12-31' || substr(ApprovedOn, 11) WHERE SentOn IS NULL;
