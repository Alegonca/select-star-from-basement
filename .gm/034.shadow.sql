-- Shadow for 034. The same records, shelved in the opposite order: a tie the query does not break comes out the other way round.
-- say (order): It comes out right only because of the order the rows happen to be stored in. Two ventures show the same amount, and nothing in your query decides between them.
CREATE OR REPLACE TABLE ventures AS SELECT * FROM ventures ORDER BY VentureRef DESC;
