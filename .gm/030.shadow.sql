-- Shadow for 030. A column may carry no real time of day at all, or a great many, and never just one.
-- One value in an all-midnight column gets an afternoon time, same day, same format.
-- say: Your query would propose the wrong type for a column where exactly one value carries a time of day.
UPDATE loans SET BatchDate = replace(BatchDate, 'T00:00', 'T14:30') WHERE LoanID = (SELECT min(LoanID) FROM loans WHERE BatchDate IS NOT NULL);
