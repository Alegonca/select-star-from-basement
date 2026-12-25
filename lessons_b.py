"""More lessons for the Training Room: lessons 18 to 22, in the format of lessons.LESSONS.

The second collection: five lessons, five items, one desk upstairs to furnish.
See the docstring of lessons.py for the keys of a lesson and of each kind of drill.
"""

_GRANTS_PER_YEAR = ("WITH per_year AS (SELECT CAST(SUBSTR(ApprovedOn, 1, 4) AS INTEGER) AS yr, "
                       "COUNT(*) AS n FROM loans GROUP BY yr) ")
_PROJECTS_PER_YEAR = ("WITH per_year AS (SELECT CAST(SUBSTR(MeetingDate, 1, 4) AS INTEGER) AS yr, "
                      "COUNT(*) AS n FROM ventures GROUP BY yr) ")

MORE = [
    # ------------------------------------------------------------------ 18
    {
        "title": "UNION: stacking lists",
        "say": "UNION ALL stacks the result of one query under another and keeps every row; plain "
               "UNION does the same and then throws away the repeats. Both queries must hand back "
               "the same number of columns, and columns are matched by position, not by name. INTERSECT keeps "
               "only the rows found in both lists, and EXCEPT keeps the rows of the first list that "
               "the second does not have. A piece of text in single quotes after SELECT makes a label "
               "column, so you can tell which cabinet a row came from. An ORDER BY at the very end "
               "sorts the whole stack.",
        "pattern": "SELECT name FROM cabinet_one\nUNION ALL\nSELECT name FROM cabinet_two;\n"
                   "SELECT name FROM cabinet_one EXCEPT SELECT name FROM cabinet_two;\n"
                   "SELECT 'one' AS source, name FROM cabinet_one\nUNION ALL\nSELECT 'two', name FROM cabinet_two;",
        "demo": [
            {"sql": "SELECT 'ventures' AS source, COUNT(*) AS records FROM venture_countries UNION ALL SELECT 'loans', COUNT(*) FROM loan_countries",
             "note": "Two queries, one result: the second row was stacked under the first. The text in quotes is a label column, and the column names come from the first query."},
            {"sql": "SELECT Label FROM venture_tags INTERSECT SELECT Label FROM loan_tags ORDER BY Label LIMIT 5",
             "note": "INTERSECT kept only the labels found in both cabinets, each once. The ORDER BY and LIMIT at the end apply to the combined list."},
        ],
        "quest": {
            "hook": "Word has come down that a desk upstairs has been set aside for you, and that there "
                    "is nothing on it. The receptionist can help, in exchange for a favour: he keeps "
                    "one list of countries copied from the venture folders and another from the "
                    "starter loan folders, and wants them stacked into one. The stapler for the job is "
                    "chained to his counter with a {lock_digits}-digit padlock, set to the number of countries "
                    "that are on a starter loan and on no venture.",
            "lock": "The chain on the receptionist's stapler has a {lock_digits}-digit padlock.",
            "item": "a stapler",
            "item_text": "Grey, heavy, government issue. It joins two lists into one and keeps the repeats unless told otherwise.",
            "outro": "The padlock opens. The receptionist staples his two lists together, finds a second stapler in the drawer underneath, and says the first may as well go upstairs with you. A desk has to start somewhere.",
        },
        "drills": [
            {"id": "union-predict", "facts": {'a, b, tot, longer': "SELECT (SELECT COUNT(*) FROM venture_countries WHERE CountryName = 'Echolia'), (SELECT COUNT(*) FROM loan_countries WHERE CountryName = 'Echolia'), (SELECT COUNT(*) FROM venture_countries WHERE CountryName = 'Echolia') + (SELECT COUNT(*) FROM loan_countries WHERE CountryName = 'Echolia'), GREATEST((SELECT COUNT(*) FROM venture_countries WHERE CountryName = 'Echolia'), (SELECT COUNT(*) FROM loan_countries WHERE CountryName = 'Echolia'))"}, "assume": ["SELECT (SELECT COUNT(*) FROM venture_countries WHERE CountryName = 'Echolia') >= 2 AND (SELECT COUNT(*) FROM loan_countries WHERE CountryName = 'Echolia') >= 2 AND (SELECT COUNT(*) FROM venture_countries WHERE CountryName = 'Echolia') <> (SELECT COUNT(*) FROM loan_countries WHERE CountryName = 'Echolia')"], "kind": "choice",
             "ask": "Echolia is on {a} records in venture_countries and on {b} in loan_countries. How many rows does this query return?",
             "show": "SELECT CountryName FROM venture_countries WHERE CountryName = 'Echolia' UNION ALL SELECT CountryName FROM loan_countries WHERE CountryName = 'Echolia'",
             "options": ["{tot}: every record from both cabinets", "1: the name Echolia, once", "{longer}: the length of the longer list"],
             "answer": 0, "run": True,
             "why_not": {"B": "One row is what plain UNION would leave. The ALL keeps every row, repeats included.", "C": "Stacking puts one list under the other. It does not choose the longer of the two."},
             "why": "UNION ALL stacks the second list under the first and throws nothing away. Plain UNION, without the ALL, would remove the repeats and leave one row."},
            {"id": "union-blank", "kind": "blank",
             "do": "One list of every CountryName that appears in venture_countries or in loan_countries, each name once however often it appears. One word is missing.",
             "template": "SELECT CountryName FROM venture_countries ____ SELECT CountryName FROM loan_countries", "fill": "UNION",
             "sql": "SELECT CountryName FROM venture_countries UNION SELECT CountryName FROM loan_countries",
             "tip": "The word that stacks two lists. Leave the ALL off and the repeats go."},
            {"id": "union-tag-pairs",
             "do": "loan_tags and loan_topics each have a TagID and a Label. Make one list of every different pair that appears in either cabinet. Two columns: TagID, Label. Each pair once.",
             "sql": "SELECT TagID, Label FROM loan_tags UNION SELECT TagID, Label FROM loan_topics",
             "tip": "Both queries must hand back the same number of columns, in the same order: SELECT TagID, Label FROM loan_tags UNION SELECT TagID, Label FROM loan_topics.",
             "broken": {"sql": "SELECT TagID, Label FROM loan_tags UNION SELECT Label FROM loan_topics",
                        "note": "The receptionist stacked a list of two columns on a list of one. The cabinet declines."},
             "mistakes": [
                 {"sql": "SELECT TagID, Label FROM loan_tags UNION ALL SELECT TagID, Label FROM loan_topics",
                  "say": "Every record of both cabinets came back, repeats and all. Drop the ALL so that each pair appears once."},
                 {"sql": "SELECT TagID, Label FROM loan_tags UNION SELECT Label, TagID FROM loan_topics",
                  "say": "It ran, which is the worrying part. UNION lines columns up by position, not by name, so the second cabinet's labels landed under TagID. List the columns in the same order in both queries."},
                 {"sql": "SELECT Label FROM loan_tags UNION SELECT Label FROM loan_topics",
                  "say": "One column came back and two were asked for. Select TagID and Label in both queries."},
             ]},
            {"id": "union-label-counts", "kind": "blank",
             "do": "How many records does each of the three tag cabinets hold? Three small queries stacked, one per cabinet. Two columns: the cabinet's name as a label, then its number of records. A label is a piece of text, so it goes in single quotes. Two of the three queries are on the blackboard. Type the rest of the third, for loan_topics: everything after its SELECT.",
             "template": "SELECT 'venture_tags', COUNT(*) FROM venture_tags UNION ALL SELECT 'loan_tags', COUNT(*) FROM loan_tags UNION ALL SELECT ____",
             "fill": "'loan_topics', COUNT(*) FROM loan_topics",
             "sql": "SELECT 'venture_tags', COUNT(*) FROM venture_tags UNION ALL SELECT 'loan_tags', COUNT(*) FROM loan_tags UNION ALL SELECT 'loan_topics', COUNT(*) FROM loan_topics",
             "tip": "The same shape as the two queries before it: the label in single quotes, a comma, COUNT(*), then FROM and the cabinet. 'loan_topics', COUNT(*) FROM loan_topics.",
             "mistakes": [
                 {"fill": "COUNT(*), 'loan_topics' FROM loan_topics", "sql": "SELECT 'venture_tags', COUNT(*) FROM venture_tags UNION ALL SELECT 'loan_tags', COUNT(*) FROM loan_tags UNION ALL SELECT COUNT(*), 'loan_topics' FROM loan_topics",
                  "say": "The count came first and the label second. Columns are matched by position, so the third query must follow the order of the first two: label, then count."},
                 {"fill": "loan_topics, COUNT(*) FROM loan_topics", "sql": "SELECT 'venture_tags', COUNT(*) FROM venture_tags UNION ALL SELECT 'loan_tags', COUNT(*) FROM loan_tags UNION ALL SELECT loan_topics, COUNT(*) FROM loan_topics",
                  "say": "Without the single quotes the cabinet goes looking for a column called loan_topics. A label is a piece of text: quote it."},
                 {"fill": "COUNT(*) FROM loan_topics", "sql": "SELECT 'venture_tags', COUNT(*) FROM venture_tags UNION ALL SELECT 'loan_tags', COUNT(*) FROM loan_tags UNION ALL SELECT COUNT(*) FROM loan_topics",
                  "say": "One column stacked under two. Every query in the stack must hand back the same number of columns: put the label, in single quotes, in front of the count."},
             ]},
            {"id": "union-intersect",
             "do": "Which Labels are used both in loan_tags and in loan_topics? One column: Label, each once, A to Z.",
             "sql": "SELECT Label FROM loan_tags INTERSECT SELECT Label FROM loan_topics ORDER BY Label", "ordered": True,
             "tip": "SELECT Label FROM loan_tags INTERSECT SELECT Label FROM loan_topics ORDER BY Label.",
             "mistakes": [
                 {"sql": "SELECT Label FROM loan_tags UNION SELECT Label FROM loan_topics ORDER BY Label",
                  "say": "That is every label from either cabinet. INTERSECT keeps only the ones found in both."},
                 {"sql": "SELECT Label FROM loan_tags EXCEPT SELECT Label FROM loan_topics ORDER BY Label",
                  "say": "Those are the labels of loan_tags that loan_topics does not have, the opposite of what was asked. Use INTERSECT."},
                 {"sql": "SELECT a.Label FROM loan_tags a JOIN loan_topics b ON b.Label = a.Label ORDER BY a.Label",
                  "say": "A join finds the shared labels too, but once for every pair of matching records: tens of thousands of rows. INTERSECT hands back each shared label once."},
             ]},
            {"id": "union-except",
             "do": "Which Labels appear in loan_topics but never in venture_tags? One column: Label, each once, A to Z. EXCEPT sits where INTERSECT sat in the last drill, and keeps the rows of the first list that the second does not have.",
             "sql": "SELECT Label FROM loan_topics EXCEPT SELECT Label FROM venture_tags ORDER BY Label", "ordered": True,
             "tip": "SELECT Label FROM loan_topics EXCEPT SELECT Label FROM venture_tags ORDER BY Label. The list you start from goes first.",
             "mistakes": [
                 {"sql": "SELECT Label FROM venture_tags EXCEPT SELECT Label FROM loan_topics ORDER BY Label",
                  "say": "EXCEPT is not symmetrical: that is the long list of venture labels that loan_topics lacks. Put loan_topics first."},
                 {"sql": "SELECT Label FROM loan_topics INTERSECT SELECT Label FROM venture_tags ORDER BY Label",
                  "say": "Those are the labels the two cabinets share. You want the ones the second cabinet lacks: EXCEPT."},
                 {"sql": "SELECT Label FROM loan_topics WHERE Label NOT IN (SELECT Label FROM venture_tags) ORDER BY Label",
                  "say": "The right labels, repeated once for every record that carries them. EXCEPT removes repeats by itself; with NOT IN you would need DISTINCT as well."},
             ]},
            {"id": "union-lock", "kind": "value",
             "do": "The stapler's padlock: loan_countries and venture_countries both have a CountryID. How many different countries appear in loan_countries but in no record of venture_countries? Type the number.",
             "sql": "SELECT COUNT(*) FROM (SELECT CountryID FROM loan_countries EXCEPT SELECT CountryID FROM venture_countries)",
             "tip": "SELECT CountryID FROM loan_countries EXCEPT SELECT CountryID FROM venture_countries; then count the rows.",
             "mistakes": [
                 {"sql": "SELECT COUNT(*) FROM (SELECT CountryID FROM venture_countries EXCEPT SELECT CountryID FROM loan_countries)",
                  "say": "That is the question asked backwards: countries on a venture and on no starter loan. EXCEPT keeps the rows of the list that comes first."},
                 {"sql": "SELECT COUNT(*) FROM loan_countries WHERE CountryID NOT IN (SELECT CountryID FROM venture_countries)",
                  "say": "Those are records, not countries: a country on several loans was counted once for each. EXCEPT hands each one back once, and so does DISTINCT."},
                 {"sql": "SELECT COUNT(*) FROM (SELECT CountryID FROM loan_countries INTERSECT SELECT CountryID FROM venture_countries)",
                  "say": "Those are the countries found in both cabinets, which is INTERSECT's answer. The padlock wants the ones the second cabinet lacks."},
             ]},
        ],
    },
    # ------------------------------------------------------------------ 19
    {
        "title": "OVER: ranking inside piles",
        "say": "A window function works something out for each record by looking at other records, "
               "and unlike GROUP BY it keeps every record on the page. OVER says which others: "
               "PARTITION BY makes the piles and ORDER BY lines each pile up. ROW_NUMBER() numbers "
               "the line 1, 2, 3 whatever happens; RANK() gives equal values the same number and "
               "then skips; DENSE_RANK() does not skip. COUNT(*) OVER (PARTITION BY x) writes the "
               "size of the pile beside every record in it. QUALIFY filters on a window result, the "
               "way HAVING filters on an aggregate.",
        "pattern": "SELECT name, pile, amount,\n       RANK() OVER (PARTITION BY pile ORDER BY amount DESC) AS pos\n"
                   "FROM cabinet\nQUALIFY pos <= 3;\n"
                   "SELECT name, pile, COUNT(*) OVER (PARTITION BY pile) FROM cabinet;",
        "demo": [
            {"sql": "SELECT AmountLent AS amount, ROW_NUMBER() OVER (ORDER BY AmountLent DESC) AS row_no, RANK() OVER (ORDER BY AmountLent DESC) AS rnk, DENSE_RANK() OVER (ORDER BY AmountLent DESC) AS dense FROM loans WHERE Region = 'Static Sea' ORDER BY row_no LIMIT 8",
             "facts": {'t, nxt': "SELECT COUNT(*), COUNT(*) + 1 FROM loans WHERE Region = 'Static Sea' AND AmountLent = (SELECT MAX(AmountLent) FROM loans WHERE Region = 'Static Sea')"}, "assume": ["SELECT COUNT(*) BETWEEN 2 AND 7 FROM loans WHERE Region = 'Static Sea' AND AmountLent = (SELECT MAX(AmountLent) FROM loans WHERE Region = 'Static Sea')"],
             "note": "{t:Word} loans tie at the top. ROW_NUMBER counts straight on regardless, RANK calls all {t:word} 1 and gives the next loan {nxt}, and DENSE_RANK calls it 2."},
            {"sql": "SELECT CountryName, Region, COUNT(*) OVER (PARTITION BY Region) AS in_region FROM countries ORDER BY CountryName LIMIT 5",
             "note": "No GROUP BY, so every country keeps its row; the third column is the size of that country's region pile, repeated beside each member."},
            {"sql": "SELECT ShortName, Type, Approved, RANK() OVER (PARTITION BY Type ORDER BY Approved DESC) AS pos FROM firms QUALIFY pos = 1 ORDER BY Type, ShortName",
             "note": "Each firm was ranked inside its Type by its number of approved ventures, and QUALIFY kept position 1 of each pile. Firms level at the top of a pile share position 1, so a pile can keep more than one row. WHERE could not have done it: WHERE runs before the ranking exists."},
        ],
        "quest": {
            "hook": "The caretaker is painting a board of the starter loans in each region, in order "
                    "of size, one line to a position, and has met a difficulty: some loans are exactly as "
                    "large as each other. Equal loans share a line, he has decided, and no line is left "
                    "blank after them. What he cannot decide is how many lines to rule. The lamp he needs "
                    "to see the board by is shut in the meter cupboard, which has a {lock_digits}-digit "
                    "dial. He set it to the number of lines the Static Sea board needs, back "
                    "when he thought he knew.",
            "lock": "The meter cupboard has a {lock_digits}-digit dial.",
            "item": "a desk lamp",
            "item_text": "Green shade, brass stem. It lights one pile of paper at a time and shows plainly which sheets are on top.",
            "outro": "The cupboard opens. The caretaker rules his lines, the right number of them this time, and when the paint is dry he hands you the lamp: he can manage the rest by daylight, he says, and your desk upstairs is in a dark corner.",
        },
        "drills": [
            {"id": "over-predict", "facts": {'n, t': "SELECT COUNT(*), COUNT(DISTINCT Type) FROM firms WHERE Country = 'Modemia'"}, "assume": ["SELECT COUNT(*) > COUNT(DISTINCT Type) AND COUNT(DISTINCT Type) > 1 AND COUNT(*) = COUNT(Type) FROM firms WHERE Country = 'Modemia'"], "kind": "choice",
             "ask": "{n:Word} firms are based in Modemia, of {t:word} different Types. GROUP BY Type would hand back {t:word} rows. How many rows does this query return?",
             "show": "SELECT ShortName, Type, COUNT(*) OVER (PARTITION BY Type) AS of_this_type FROM firms WHERE Country = 'Modemia'",
             "options": ["{t}: one per Type", "{n}: every firm, with the size of its Type's pile beside it", "1: only the largest pile"],
             "answer": 1, "run": True,
             "why_not": {"A": "{t:Word} rows is GROUP BY's answer. A window function squashes nothing.", "C": "Nothing in the query picks out a largest pile: there is no ORDER BY and no LIMIT."},
             "why": "A window function does not squash anything. Each firm keeps its row, and COUNT(*) OVER (PARTITION BY Type) writes the size of its pile next to it."},
            {"id": "over-rank-blank", "facts": {'p, t, nxt, dense': "SELECT pos, n, pos + n, pos + 1 FROM (SELECT RANK() OVER (ORDER BY AmountLent DESC) AS pos, COUNT(*) OVER (PARTITION BY AmountLent) AS n FROM loans WHERE Region = 'Static Sea' AND AmountLent IS NOT NULL) WHERE n >= 2 ORDER BY pos LIMIT 1"}, "assume": ["SELECT COUNT(*) > COUNT(DISTINCT AmountLent) FROM loans WHERE Region = 'Static Sea' AND AmountLent IS NOT NULL"], "kind": "blank",
             "do": "Starter loans whose Region is 'Static Sea': AmountLent and its position, largest first. Equal amounts share a position and the positions after a tie are skipped, so the {t:word} loans of the first tie on the list all show {p} and the loan after them shows {nxt}. Type the missing function name.",
             "template": "SELECT AmountLent, ____() OVER (ORDER BY AmountLent DESC) FROM loans WHERE Region = 'Static Sea'", "fill": "RANK",
             "sql": "SELECT AmountLent, RANK() OVER (ORDER BY AmountLent DESC) FROM loans WHERE Region = 'Static Sea'",
             "tip": "Four letters. ROW_NUMBER would give the {t:word} tied loans {t:word} different numbers, and DENSE_RANK would call the loan after them {dense}. The one wanted lets equals share a number and then leaves a gap."},
            {"id": "over-partition-rank",
             "do": "In the countries cabinet, the StarterLoans column is each country's number of starter loans as published. Show Region, CountryName, StarterLoans, and the country's position within its own Region by StarterLoans, largest first. Use RANK, so equal numbers share a position. Four columns, every country.",
             "sql": "SELECT Region, CountryName, StarterLoans, RANK() OVER (PARTITION BY Region ORDER BY StarterLoans DESC) FROM countries",
             "tip": "The fourth column is RANK() OVER (PARTITION BY Region ORDER BY StarterLoans DESC). PARTITION BY starts the numbering again in each region. If countries with the same StarterLoans show different numbers, that is ROW_NUMBER, which hands them out among equals in no settled order: RANK lets equals share.",
             "mistakes": [
                 {"sql": "SELECT Region, CountryName, StarterLoans, RANK() OVER (ORDER BY StarterLoans DESC) FROM countries",
                  "say": "The positions run across the whole cabinet, so most regions have no position 1. Add PARTITION BY Region inside OVER."},
                 {"sql": "SELECT Region, CountryName, StarterLoans, RANK() OVER (PARTITION BY Region ORDER BY StarterLoans) FROM countries",
                  "say": "Position 1 went to the countries with the fewest loans. Add DESC after StarterLoans inside OVER."},
                 {"sql": "SELECT Region, CountryName, StarterLoans, DENSE_RANK() OVER (PARTITION BY Region ORDER BY StarterLoans DESC) FROM countries",
                  "say": "Those positions have no gaps after a tie, which is DENSE_RANK. RANK was asked for."},
             ]},
            {"id": "over-qualify", "assume": ['SELECT COUNT(*) > 0 FROM (SELECT Region FROM (SELECT Region, RANK() OVER (PARTITION BY Region ORDER BY StarterLoans DESC) AS pos FROM countries) WHERE pos <= 3 GROUP BY Region HAVING COUNT(*) > 3)'],
             "do": "The same ranking of countries within their Region by StarterLoans, largest first, with RANK, but keep only positions 1 to 3 of each Region. Four columns: Region, CountryName, StarterLoans, position. Because of ties, a region may show more than three countries.",
             "sql": "SELECT Region, CountryName, StarterLoans, RANK() OVER (PARTITION BY Region ORDER BY StarterLoans DESC) AS pos FROM countries QUALIFY pos <= 3",
             "tip": "WHERE runs before the window is worked out, so it cannot see the position. QUALIFY runs after: name the rank AS pos and end the query with QUALIFY pos <= 3. If no region shows more than three countries, ROW_NUMBER was typed: it gives tied countries different numbers and keeps whichever three it happened to number first. RANK lets equals share.",
             "broken": {"sql": "SELECT Region, CountryName, StarterLoans, RANK() OVER (PARTITION BY Region ORDER BY StarterLoans DESC) AS pos FROM countries WHERE pos <= 3",
                        "note": "The caretaker filtered with WHERE. The cabinet explains, for once quite plainly, why not."},
             "mistakes": [
                 {"sql": "SELECT Region, CountryName, StarterLoans, RANK() OVER (PARTITION BY Region ORDER BY StarterLoans DESC) AS pos FROM countries",
                  "say": "Every country is listed. End the query with QUALIFY pos <= 3."},
                 {"sql": "SELECT Region, CountryName, StarterLoans, DENSE_RANK() OVER (PARTITION BY Region ORDER BY StarterLoans DESC) AS pos FROM countries QUALIFY pos <= 3",
                  "say": "More countries than expected: DENSE_RANK leaves no gaps, so more of them fit under 3. Use RANK."},
                 {"sql": "SELECT Region, CountryName, StarterLoans, RANK() OVER (PARTITION BY Region ORDER BY StarterLoans DESC) AS pos FROM countries QUALIFY pos < 3",
                  "say": "Position 3 is missing. 'Positions 1 to 3' is pos <= 3."},
                 {"sql": "SELECT Region, CountryName, StarterLoans, RANK() OVER (ORDER BY StarterLoans DESC) AS pos FROM countries QUALIFY pos <= 3",
                  "say": "Those are the top three of the whole cabinet. Add PARTITION BY Region so that each region has its own top three."},
             ]},
            {"id": "over-dense-predict", "facts": {'dense, rank, rows': "SELECT string_agg(CAST(d AS VARCHAR), ', ' ORDER BY rn), string_agg(CAST(r AS VARCHAR), ', ' ORDER BY rn), string_agg(CAST(rn AS VARCHAR), ', ' ORDER BY rn) FROM (SELECT DENSE_RANK() OVER w AS d, RANK() OVER w AS r, ROW_NUMBER() OVER w AS rn FROM loans WHERE Region = 'Vector Alps' AND AmountLent IS NOT NULL WINDOW w AS (ORDER BY AmountLent DESC)) WHERE rn <= 4"}, "assume": ["SELECT COUNT(*) = 3 FROM (SELECT DISTINCT unnest([dense, rnk, numbered]) FROM (SELECT string_agg(CAST(d AS VARCHAR), ', ' ORDER BY rn), string_agg(CAST(r AS VARCHAR), ', ' ORDER BY rn), string_agg(CAST(rn AS VARCHAR), ', ' ORDER BY rn) FROM (SELECT DENSE_RANK() OVER w AS d, RANK() OVER w AS r, ROW_NUMBER() OVER w AS rn FROM loans WHERE Region = 'Vector Alps' AND AmountLent IS NOT NULL WINDOW w AS (ORDER BY AmountLent DESC)) WHERE rn <= 4) AS t(dense, rnk, numbered))"], "kind": "choice",
             "ask": "In the Region 'Vector Alps', some of the four largest starter loans were approved for exactly the same amount. This query numbers the loans with DENSE_RANK, largest first. What does pos show on the first four rows?",
             "show": "SELECT AmountLent, DENSE_RANK() OVER (ORDER BY AmountLent DESC) AS pos FROM loans WHERE Region = 'Vector Alps' ORDER BY pos LIMIT 5",
             "options": ["{rank}", "{rows}", "{dense}"],
             "answer": 2, "run": True,
             "why_not": {"A": "{rank} is RANK: equals share a number and the next one is skipped. DENSE_RANK skips nothing.", "B": "{rows} is ROW_NUMBER, which counts straight on and lets nobody share. Both of the others let equals share."},
             "why": "DENSE_RANK lets equal amounts share a position, as RANK does, and then carries on with the very next number, leaving no gap. No PARTITION BY was needed: the WHERE had already left one region."},
            {"id": "over-count-pile",
             "do": "From the loans cabinet, only loans whose Type is Shared: LoanID, Region, and the number of Shared loans in that loan's Region. Three columns, one row per loan.",
             "sql": "SELECT LoanID, Region, COUNT(*) OVER (PARTITION BY Region) FROM loans WHERE Type = 'Shared'",
             "tip": "COUNT(*) OVER (PARTITION BY Region), with WHERE Type = 'Shared'. The WHERE runs first, so the window counts only what is left.",
             "mistakes": [
                 {"sql": "SELECT Region, COUNT(*) FROM loans WHERE Type = 'Shared' GROUP BY Region",
                  "say": "GROUP BY squashed the loans into one row per region. A window keeps every loan: COUNT(*) OVER (PARTITION BY Region), and no GROUP BY."},
                 {"sql": "SELECT LoanID, Region, COUNT(*) OVER (PARTITION BY Region) FROM loans",
                  "say": "Every loan is listed and counted. Keep only the Shared ones with WHERE Type = 'Shared'."},
                 {"sql": "SELECT LoanID, Region, COUNT(*) OVER () FROM loans WHERE Type = 'Shared'",
                  "say": "Every row shows the same total, so the window is one single pile. An empty OVER () does that, and so does PARTITION BY Type here, because the WHERE has left only one Type. The piles wanted are the regions: PARTITION BY Region."},
             ]},
            {"id": "over-lock", "kind": "value",
             "do": "For the caretaker's board: number the starter loans within each Region by AmountLent, largest first, so that equal amounts share a position and no position is skipped after them. What is the last position handed out in the Region 'Static Sea'? Type the number.",
             "sql": "SELECT MAX(pos) FROM (SELECT Region, DENSE_RANK() OVER (PARTITION BY Region ORDER BY AmountLent DESC) AS pos FROM loans) WHERE Region = 'Static Sea'",
             "tip": "SELECT Region, DENSE_RANK() OVER (PARTITION BY Region ORDER BY AmountLent DESC) AS pos FROM loans ORDER BY Region, pos DESC; then read the first Static Sea row. Or wrap the query in brackets and ask for MAX(pos) with a WHERE on Region.",
             "mistakes": [
                 {"sql": "SELECT MAX(pos) FROM (SELECT Region, ROW_NUMBER() OVER (PARTITION BY Region ORDER BY AmountLent DESC) AS pos FROM loans) WHERE Region = 'Static Sea'",
                  "say": "That is the number of loans in the region. ROW_NUMBER ends there, a line for every loan, and RANK ends there too whenever the smallest loan stands alone, because RANK skips numbers after each tie. On this board equal loans share a line and nothing is skipped: DENSE_RANK."},
                 {"sql": "SELECT MAX(pos) FROM (SELECT Region, RANK() OVER (PARTITION BY Region ORDER BY AmountLent DESC) AS pos FROM loans) WHERE Region = 'Static Sea'",
                  "say": "That is where RANK ends. RANK skips numbers after every tie, so its last position runs ahead of the lines the board needs. The one that shares and skips nothing is DENSE_RANK."},
                 {"sql": "SELECT MAX(pos) FROM (SELECT Region, DENSE_RANK() OVER (ORDER BY AmountLent DESC) AS pos FROM loans) WHERE Region = 'Static Sea'",
                  "say": "With no PARTITION BY the positions run across the whole cabinet, so this region's last one counts lines that belong to other regions. Each region needs a board of its own."},
                 {"sql": "SELECT MAX(pos) FROM (SELECT Region, DENSE_RANK() OVER (PARTITION BY Region ORDER BY AmountLent DESC) AS pos FROM loans)",
                  "say": "That is the longest board in the building: the last position of whichever region has the most lines. The dial was set for Static Sea alone."},
             ]},
        ],
    },
    # ------------------------------------------------------------------ 20
    {
        "title": "LAG and running totals",
        "say": "LAG(x) OVER (ORDER BY y) fetches x from the row before, so a row can be compared "
               "with its predecessor; LEAD fetches it from the row after. The first row has no "
               "predecessor and gets NULL. SUM(x) OVER (ORDER BY y) is a running total. When several "
               "rows share the same y, the running total takes them in one step and shows them all "
               "the same figure, unless you add ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW. "
               "Even then the order among equals is left to chance, so sort by something unique: y, "
               "then an id.",
        "pattern": "SELECT yr, n, n - LAG(n) OVER (ORDER BY yr) AS change FROM per_year;\n"
                   "SELECT id, SUM(amount) OVER (ORDER BY day, id) AS running_total FROM cabinet;",
        "demo": [
            {"sql": _PROJECTS_PER_YEAR + "SELECT yr, n, LAG(n) OVER (ORDER BY yr) AS year_before FROM per_year ORDER BY yr LIMIT 5",
             "facts": {'y': 'SELECT MIN(CAST(SUBSTR(MeetingDate, 1, 4) AS INTEGER)) FROM ventures'}, "note": "Step one counted ventures per year. LAG then put each year's predecessor beside it; {y} has none, so its third column is NULL."},
            {"sql": _PROJECTS_PER_YEAR + "SELECT yr, n, SUM(n) OVER (ORDER BY yr) AS so_far FROM per_year ORDER BY yr LIMIT 5",
             "note": "The same SUM you know, with OVER (ORDER BY yr): each row shows the total of its own year and every year before it."},
        ],
        "quest": {
            "hook": "The clock-winder keeps a tally of the starter loans approved in each year and "
                    "is sure that one year's figure dropped well below the year before. He cannot say "
                    "which, because he has only ever looked at one year at a time. The tear-off "
                    "calendar he has promised you is in a tin with a {lock_digits}-digit lock, set to the year "
                    "of the largest drop in the count. The cabinet does not say why.",
            "lock": "The clock-winder's tin opens to a {lock_digits}-digit year.",
            "item": "a tear-off calendar",
            "item_text": "One page per day. Each page can see the one before it, which is more than most records manage.",
            "outro": "The tin opens. The clock-winder tears off the top page, reads it, consults the page beneath, and pronounces the calendar accurate to within a day. It is yours, for the desk.",
        },
        "drills": [
            {"id": "lag-predict", "facts": {'y, n': 'SELECT CAST(SUBSTR(ApprovedOn, 1, 4) AS INTEGER) AS yr, COUNT(*) AS n FROM loans WHERE ApprovedOn IS NOT NULL GROUP BY yr ORDER BY yr LIMIT 1'}, "kind": "choice",
             "ask": "The earliest year of approval in the loans cabinet is {y}, with {n} loans. What does the year_before column show on the {y} row?",
             "show": _GRANTS_PER_YEAR + "SELECT yr, n, LAG(n) OVER (ORDER BY yr) AS year_before FROM per_year ORDER BY yr",
             "options": ["0", "{n}, its own figure", "NULL: there is no row before it"],
             "answer": 2, "run": True,
             "why_not": {"A": "0 would be a claim that the year before had no loans. There is no year before on the list, which is a different thing.", "B": "LAG never hands a row its own figure. It looks one row back, and here nothing is there."},
             "why": "LAG looks one row back along the ORDER BY. The first row has nothing behind it, and the cabinet says so with NULL, not with 0."},
            {"id": "lag-lead-blank", "kind": "blank",
             "do": "Each year of approval in the loans cabinet, its number of loans, and the number of loans of the year after it. Three columns, earliest year first. Type the missing function name.",
             "template": _GRANTS_PER_YEAR + "SELECT yr, n, ____(n) OVER (ORDER BY yr) FROM per_year ORDER BY yr", "fill": "LEAD",
             "sql": _GRANTS_PER_YEAR + "SELECT yr, n, LEAD(n) OVER (ORDER BY yr) FROM per_year ORDER BY yr", "ordered": True,
             "tip": "LAG looks back one row. Its opposite, four letters, looks ahead."},
            {"id": "lag-change",
             "do": "MeetingDate in ventures is text like 1975-10-16. Begin with the step that counts ventures per year, as the worked example did: WITH per_year AS (SELECT CAST(SUBSTR(MeetingDate, 1, 4) AS INTEGER) AS yr, COUNT(*) AS n FROM ventures GROUP BY yr). Then, reading per_year: the year, the number of ventures, and the change in that number from the year before (this year minus last year; the first year has none). Three columns, earliest year first.",
             "sql": _PROJECTS_PER_YEAR + "SELECT yr, n, n - LAG(n) OVER (ORDER BY yr) FROM per_year ORDER BY yr", "ordered": True,
             "tip": "After the per_year step: SELECT yr, n, n - LAG(n) OVER (ORDER BY yr) FROM per_year ORDER BY yr.",
             "mistakes": [
                 {"sql": _PROJECTS_PER_YEAR + "SELECT yr, n, LAG(n) OVER (ORDER BY yr) FROM per_year ORDER BY yr",
                  "say": "The third column shows last year's number itself. Subtract it from this year's: n - LAG(n) OVER (ORDER BY yr)."},
                 {"sql": _PROJECTS_PER_YEAR + "SELECT yr, n, LAG(n) OVER (ORDER BY yr) - n FROM per_year ORDER BY yr",
                  "say": "Every sign is the wrong way round. The change is this year minus last year."},
                 {"sql": _PROJECTS_PER_YEAR + "SELECT yr, n, n - LEAD(n) OVER (ORDER BY yr) FROM per_year ORDER BY yr",
                  "say": "LEAD fetched the following year's number, so each year is compared with the one after it. Use LAG."},
                 {"sql": "WITH per_year AS (SELECT SUBSTR(MeetingDate, 1, 4) AS yr, COUNT(*) AS n FROM ventures GROUP BY yr) SELECT yr, n, n - LAG(n) OVER (ORDER BY yr) FROM per_year ORDER BY yr",
                  "say": "The year column is text, and a number was asked for. CAST the SUBSTR AS INTEGER."},
             ]},
            {"id": "lag-running", "kind": "blank",
             "do": "ApprovedOn in loans is text that begins with the year. Per year of approval: the year as a number, the number of loans, and the running total of loans up to and including that year. Three columns, earliest year first. The per_year step is on the blackboard, and so is everything but the third column. Type it: the SUM, and its OVER.",
             "template": _GRANTS_PER_YEAR + "SELECT yr, n, ____ FROM per_year ORDER BY yr", "fill": "SUM(n) OVER (ORDER BY yr)",
             "sql": _GRANTS_PER_YEAR + "SELECT yr, n, SUM(n) OVER (ORDER BY yr) FROM per_year ORDER BY yr", "ordered": True,
             "tip": "The worked example's third column: SUM(n) OVER (ORDER BY yr). The ORDER BY inside the brackets is what makes the total accumulate.",
             "mistakes": [
                 {"fill": "SUM(n) OVER (PARTITION BY yr)", "sql": "WITH per_year AS (SELECT CAST(SUBSTR(ApprovedOn, 1, 4) AS INTEGER) AS yr, COUNT(*) AS n FROM loans GROUP BY yr) SELECT yr, n, SUM(n) OVER (PARTITION BY yr) FROM per_year ORDER BY yr",
                  "say": "PARTITION BY yr puts every year in a pile of its own, so each is added up by itself and nothing accumulates. The word wanted inside OVER is ORDER."},
                 {"fill": "SUM(n) OVER ()", "sql": "WITH per_year AS (SELECT CAST(SUBSTR(ApprovedOn, 1, 4) AS INTEGER) AS yr, COUNT(*) AS n FROM loans GROUP BY yr) SELECT yr, n, SUM(n) OVER () FROM per_year ORDER BY yr",
                  "say": "An empty OVER () adds up everything, so every row would show the grand total. ORDER BY yr inside the brackets makes it accumulate."},
                 {"fill": "SUM(n)", "sql": "WITH per_year AS (SELECT CAST(SUBSTR(ApprovedOn, 1, 4) AS INTEGER) AS yr, COUNT(*) AS n FROM loans GROUP BY yr) SELECT yr, n, SUM(n) FROM per_year ORDER BY yr",
                  "say": "A bare SUM is an aggregate and wants to squash the rows into one. OVER (ORDER BY yr) after it keeps every year on the page and adds as it goes."},
             ]},
            {"id": "lag-ties-predict", "assume": ["SELECT COUNT(*) = 6 AND MIN(AmountLent) = 44000 AND MAX(AmountLent) = 44000 FROM loans WHERE SUBSTR(ApprovedOn, 1, 10) = '1975-05-14'"], "kind": "choice",
             "ask": "Six starter loans share the ApprovedOn 1975-05-14, each for 44000 voltines. This running total is sorted by ApprovedOn alone. What do those six rows show in the running column?",
             "show": "SELECT SUBSTR(ApprovedOn, 1, 10) AS day, AmountLent AS amount, SUM(AmountLent) OVER (ORDER BY ApprovedOn) AS running FROM loans WHERE ApprovedOn < '1975-07' ORDER BY ApprovedOn",
             "options": ["Six different figures, climbing 44000 at a time", "The same figure six times: the total after all six", "An error, because the order is ambiguous"],
             "answer": 1, "run": True,
             "why_not": {"A": "That is what ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW would give. Left to itself, the running total treats rows that tie on the sort key as one step.", "C": "Ties are not an error to the cabinet. It has a rule for them, and the rule is what this question is about."},
             "why": "By default a running total includes every row that ties with the current one on the sort key, so all six loans show the day's closing figure. ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW counts row by row instead, and a unique sort key, such as ApprovedOn and then LoanID, makes the order certain."},
            {"id": "lag-running-tiebreak",
             "do": "Starter loans approved before September 1975 (ApprovedOn < '1975-09'): LoanID, AmountLent, and a running total of AmountLent that climbs one loan at a time, taking the loans in order of ApprovedOn and, within a day, of LoanID. Both keys go inside OVER: ROWS BETWEEN with ApprovedOn alone would climb row by row, but in an order within each day that nobody chose. Three columns, one row per loan; the rows may come back in any order, since each total says where its loan stood in the queue.",
             "sql": "SELECT LoanID, AmountLent, SUM(AmountLent) OVER (ORDER BY ApprovedOn, LoanID) FROM loans WHERE ApprovedOn < '1975-09'",
             "tip": "SUM(AmountLent) OVER (ORDER BY ApprovedOn, LoanID). LoanID is unique, so no two rows tie and the total climbs row by row; ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW may be added after the two keys and changes nothing. With ApprovedOn alone it does climb, but loans of the same day take their turn as the cabinet pleases, so each LoanID may show another's total.",
             "mistakes": [
                 {"sql": "SELECT LoanID, AmountLent, SUM(AmountLent) OVER (ORDER BY ApprovedOn) FROM loans WHERE ApprovedOn < '1975-09'",
                  "say": "Loans approved on the same day all show that day's closing total. Add LoanID to the ORDER BY inside OVER so that no two rows tie."},
                 {"sql": "SELECT LoanID, AmountLent, SUM(AmountLent) OVER (ORDER BY LoanID) FROM loans WHERE ApprovedOn < '1975-09'",
                  "say": "That adds the loans up in order of LoanID alone, which is not the order they were approved in. Inside OVER, sort by ApprovedOn first, then LoanID."},
                 {"sql": "SELECT LoanID, AmountLent, SUM(AmountLent) OVER (ORDER BY ApprovedOn, LoanID) FROM loans",
                  "say": "Every loan in the cabinet is listed. Keep only those with ApprovedOn < '1975-09'."},
             ]},
            {"id": "lag-lock", "kind": "value",
             "do": "For the clock-winder: count the starter loans approved in each year (the first four characters of ApprovedOn), and compare each year with the one before. In which year did the number fall the most? Type the year.",
             "sql": _GRANTS_PER_YEAR + "SELECT yr FROM (SELECT yr, n - LAG(n) OVER (ORDER BY yr) AS change FROM per_year) ORDER BY change LIMIT 1",
             "tip": "The per_year step from this lesson, then SELECT yr, n, n - LAG(n) OVER (ORDER BY yr) AS change FROM per_year ORDER BY change; the largest drop is the most negative change.",
             "mistakes": [
                 {"sql": _GRANTS_PER_YEAR + "SELECT yr FROM (SELECT yr, n - LAG(n) OVER (ORDER BY yr) AS change FROM per_year) ORDER BY change DESC LIMIT 1",
                  "say": "That is the year of the largest rise. A drop is a negative change, so the largest drop is at the other end of the sort; subtracting the wrong way round lands here as well."},
                 {"sql": _GRANTS_PER_YEAR + "SELECT yr FROM (SELECT yr, LEAD(n) OVER (ORDER BY yr) - n AS change FROM per_year) ORDER BY change LIMIT 1",
                  "say": "That is the last year before the drop, not the year of it. The fall belongs to the year whose figure is lower than its predecessor's, which is LAG's comparison, not LEAD's."},
                 {"sql": _GRANTS_PER_YEAR + "SELECT yr FROM per_year ORDER BY n LIMIT 1",
                  "say": "That is the year with the fewest loans. The clock-winder asked for the largest drop from one year to the next, which is a difference between two rows."},
             ]},
        ],
    },
    # ------------------------------------------------------------------ 21
    {
        "title": "A calendar with no holes",
        "say": "GROUP BY can only make a pile for a year that has records, so a year with nothing in "
               "it drops off the list without a word. To show it as 0, build the calendar first: "
               "range(1975, 1987) makes the numbers 1975 to 1986, stopping before its second number. "
               "Put the calendar first and LEFT JOIN the records to it, with every test on them in "
               "ON, so that each year keeps its row; COUNT a column of the joined cabinet to get a 0, "
               "and wrap a SUM in COALESCE to turn its NULL into 0. For every year with every category, CROSS JOIN "
               "the calendar with the list of categories before the LEFT JOIN. unnest(['a', 'b']) "
               "turns a list you type into rows.",
        "pattern": "SELECT y.yr, COUNT(r.id), COALESCE(SUM(r.amount), 0)\nFROM range(1975, 1987) AS y(yr)\n"
                   "LEFT JOIN cabinet r ON r.year_number = y.yr AND r.kind = 'text'\nGROUP BY y.yr\nORDER BY y.yr;",
        "demo": [
            {"sql": "SELECT yr FROM range(1975, 1979) AS y(yr)",
             "note": "A cabinet made on the spot: range counted from 1975 and stopped before 1979. AS y(yr) names the list y and its one column yr."},
            {"sql": "SELECT y.yr, COUNT(p.VentureID) AS private_micro FROM range(1975, 1980) AS y(yr) LEFT JOIN ventures p ON CAST(SUBSTR(p.MeetingDate, 1, 4) AS INTEGER) = y.yr AND p.Ownership = 'Private' AND p.Scale = 'Micro' GROUP BY y.yr ORDER BY y.yr",
             "facts": {'a, b': "SELECT COUNT(DISTINCT SUBSTR(MeetingDate, 1, 4)), 5 - COUNT(DISTINCT SUBSTR(MeetingDate, 1, 4)) FROM ventures WHERE Ownership = 'Private' AND Scale = 'Micro' AND SUBSTR(MeetingDate, 1, 4) BETWEEN '1975' AND '1979'"}, "assume": ["SELECT COUNT(DISTINCT SUBSTR(MeetingDate, 1, 4)) BETWEEN 1 AND 4 FROM ventures WHERE Ownership = 'Private' AND Scale = 'Micro' AND SUBSTR(MeetingDate, 1, 4) BETWEEN '1975' AND '1979'"],
             "note": "Private ventures of size Micro were approved in {a:word} of these years only. The calendar kept the other {b:word} on the page, and counting a column of ventures gave them 0."},
        ],
        "quest": {
            "hook": "The post room clerk has ruled up a wall planner with a column for every year from "
                    "1975 to 1986, and means to write in each the number of Private ventures of "
                    "size Small approved that year. His list of counts has fewer lines than the planner "
                    "has columns, and he suspects the list. The planner is rolled up in a postal tube "
                    "whose cap has a {lock_digits}-digit combination: the number of columns that should read 0.",
            "lock": "The cap of the postal tube has a {lock_digits}-digit combination.",
            "item": "a wall planner",
            "item_text": "Twelve columns, ruled by hand, none of them missing. The empty ones are marked 0 in ink, on principle.",
            "outro": "The cap twists off. The clerk writes a nought in each empty column, steps back, and finds the planner too wide for the post room. It will fit the wall above your desk.",
        },
        "drills": [
            {"id": "spine-predict", "assume": ["SELECT COUNT(*) FILTER (WHERE SUBSTR(ApprovedOn, 1, 4) = '1978') = 0 AND COUNT(*) > 0 FROM loans WHERE Status = 'Being Signed'"], "kind": "choice",
             "ask": "No starter loan with the Status 'Being Signed' was approved in 1978. What does this query show for 1978?",
             "show": "SELECT CAST(SUBSTR(ApprovedOn, 1, 4) AS INTEGER) AS yr, COUNT(*) AS n FROM loans WHERE Status = 'Being Signed' GROUP BY yr ORDER BY yr",
             "options": ["No row at all", "A row reading 1978 and 0", "A row reading 1978 and NULL"],
             "answer": 0, "run": True,
             "why_not": {"B": "A 0 has to be counted from something, and GROUP BY has no 1978 record to start a pile with.", "C": "A NULL would still need a 1978 row to sit in. No record, no pile, no row."},
             "why": "GROUP BY makes piles out of records, and there is no record to start a 1978 pile with. The year is not shown as 0; it is not shown."},
            {"id": "spine-range-blank", "kind": "blank",
             "do": "The calendar by itself: one column holding the numbers 1975 to 1986, one per row, twelve rows. Type the missing number.",
             "template": "SELECT yr FROM range(1975, ____) AS y(yr)", "fill": "1987",
             "sql": "SELECT yr FROM range(1975, 1987) AS y(yr)",
             "tip": "range stops before its second number, so to finish on 1986 it has to be told the year after."},
            {"id": "spine-left-join", "kind": "blank",
             "do": "The last months of any cabinet are unfinished business: on a calendar that ran to 1986 the last 0 could mean 'not published yet', not 'none', so this calendar stops at 1985. Beside each year from 1975 to 1985: the number of starter loans with the Status 'Being Signed' approved in it, 0 where there were none. Two columns, eleven rows, earliest year first. The calendar comes first, loans is LEFT JOINed to it, and both tests sit in ON, so every year keeps its row. One thing is missing: the count itself, written so that an empty year reads 0.",
             "template": "SELECT y.yr, ____ FROM range(1975, 1986) AS y(yr) LEFT JOIN loans r ON CAST(SUBSTR(r.ApprovedOn, 1, 4) AS INTEGER) = y.yr AND r.Status = 'Being Signed' GROUP BY y.yr ORDER BY y.yr", "fill": "COUNT(r.LoanID)",
             "sql": "SELECT y.yr, COUNT(r.LoanID) FROM range(1975, 1986) AS y(yr) LEFT JOIN loans r ON CAST(SUBSTR(r.ApprovedOn, 1, 4) AS INTEGER) = y.yr AND r.Status = 'Being Signed' GROUP BY y.yr ORDER BY y.yr", "ordered": True,
             "tip": "An empty year still has one row, with NULL in every column that came from loans. COUNT of such a column skips the NULL and says 0: COUNT(r.LoanID) will do.",
             "mistakes": [
                 {"fill": "COUNT(*)", "sql": "SELECT y.yr, COUNT(*) FROM range(1975, 1986) AS y(yr) LEFT JOIN loans r ON CAST(SUBSTR(r.ApprovedOn, 1, 4) AS INTEGER) = y.yr AND r.Status = 'Being Signed' GROUP BY y.yr ORDER BY y.yr",
                  "say": "The empty years would show 1: COUNT(*) counts rows, and an empty year still has its one row of NULLs. Count a column that came from loans."},
                 {"fill": "COUNT(y.yr)", "sql": "SELECT y.yr, COUNT(y.yr) FROM range(1975, 1986) AS y(yr) LEFT JOIN loans r ON CAST(SUBSTR(r.ApprovedOn, 1, 4) AS INTEGER) = y.yr AND r.Status = 'Being Signed' GROUP BY y.yr ORDER BY y.yr",
                  "say": "y.yr comes from the calendar and is never NULL, so the empty years would show 1. Count a column that came from loans."},
             ]},
            {"id": "spine-coalesce",
             "do": "The same calendar, 1975 to 1985, and beside each year the total AmountLent of the starter loans of Type Shared approved in it, 0 where there were none. Two columns: year, total. Eleven rows, earliest year first.",
             "sql": "SELECT y.yr, COALESCE(SUM(r.AmountLent), 0) FROM range(1975, 1986) AS y(yr) LEFT JOIN loans r ON CAST(SUBSTR(r.ApprovedOn, 1, 4) AS INTEGER) = y.yr AND r.Type = 'Shared' GROUP BY y.yr ORDER BY y.yr", "ordered": True,
             "tip": "The same calendar and LEFT JOIN, with AND r.Type = 'Shared' in the ON. A SUM over no records is NULL, so show COALESCE(SUM(r.AmountLent), 0).",
             "broken": {"sql": "SELECT y.yr, COALESCE(SUM(r.AmountLent), 0) FROM range(1975, 1986) AS y(yr) LEFT JOIN loans r ON CAST(SUBSTR(r.ApprovedOn, 1, 4) AS INTEGER) = y.yr WHERE r.Type = 'Shared' GROUP BY y.yr ORDER BY y.yr",
                        "note": "The post room clerk put the test on Type in WHERE. It runs. Count the years that come back."},
             "mistakes": [
                 {"sql": "SELECT y.yr, COALESCE(SUM(r.AmountLent), 0) FROM range(1975, 1986) AS y(yr) LEFT JOIN loans r ON CAST(SUBSTR(r.ApprovedOn, 1, 4) AS INTEGER) = y.yr WHERE r.Type = 'Shared' GROUP BY y.yr ORDER BY y.yr",
                  "say": "Only the years that had a Shared loan came back. The test on Type in WHERE threw the empty years away again; move it into the ON, after AND."},
                 {"sql": "SELECT y.yr, SUM(r.AmountLent) FROM range(1975, 1986) AS y(yr) LEFT JOIN loans r ON CAST(SUBSTR(r.ApprovedOn, 1, 4) AS INTEGER) = y.yr AND r.Type = 'Shared' GROUP BY y.yr ORDER BY y.yr",
                  "say": "All eleven years are there, but the empty ones show NULL: a SUM over nothing is NULL, not 0. Wrap it in COALESCE( ... , 0)."},
                 {"sql": "SELECT y.yr, COALESCE(SUM(r.AmountLent), 0) FROM range(1975, 1986) AS y(yr) LEFT JOIN loans r ON CAST(SUBSTR(r.ApprovedOn, 1, 4) AS INTEGER) = y.yr GROUP BY y.yr ORDER BY y.yr",
                  "say": "Those totals include the Single loans. Add AND r.Type = 'Shared' to the ON."},
                 {"sql": "SELECT y.yr, COALESCE(SUM(r.AmountLent), 0) FROM range(1975, 1987) AS y(yr) LEFT JOIN loans r ON CAST(SUBSTR(r.ApprovedOn, 1, 4) AS INTEGER) = y.yr AND r.Type = 'Shared' GROUP BY y.yr ORDER BY y.yr",
                  "say": "Twelve years: the calendar runs on to 1986, a year this request does not ask for. Stop at 1985: range(1975, 1986)."},
             ]},
            {"id": "spine-cross-predict", "kind": "choice",
             "ask": "CROSS JOIN pairs every row of one list with every row of the other. Here the calendar has 3 years and the typed list has 4 sizes. How many rows come back?",
             "show": "SELECT y.yr, s.size FROM range(1984, 1987) AS y(yr) CROSS JOIN (SELECT unnest(['Micro', 'Small', 'Medium', 'Large']) AS size) s",
             "options": ["7: three years and then four sizes", "3: one per year", "12: every year with every size"],
             "answer": 2, "run": True,
             "why_not": {"A": "Seven is what stacking the two lists would give, and stacking is UNION ALL's job. CROSS JOIN pairs.", "B": "One row per year would need something to choose a single size for it. Nothing here chooses."},
             "why": "A CROSS JOIN has no ON: nothing is matched, everything is paired. Three years times four sizes is the full grid, including pairs for which no venture exists, and unnest turned the typed list into its four rows."},
            {"id": "spine-grid", "facts": {'n': 'SELECT 4 * COUNT(*) FROM (SELECT DISTINCT RiskClass FROM ventures)'}, "kind": "blank",
             "do": "For every year from 1979 to 1982 and every RiskClass category in the ventures cabinet: the year, the category, and the number of ventures of that category approved that year (the year of MeetingDate), 0 where there were none. Three columns, {n} rows. The grid is the calendar CROSS JOINed with the list of categories, and ventures is LEFT JOINed to it. A venture belongs in a cell when it matches the cell's year and its category. The year test is in the ON. Type the other.",
             "template": "SELECT y.yr, s.RiskClass, COUNT(p.VentureID) FROM range(1979, 1983) AS y(yr) CROSS JOIN (SELECT DISTINCT RiskClass FROM ventures) s LEFT JOIN ventures p ON CAST(SUBSTR(p.MeetingDate, 1, 4) AS INTEGER) = y.yr AND ____ GROUP BY y.yr, s.RiskClass", "fill": "p.RiskClass = s.RiskClass",
             "sql": "SELECT y.yr, s.RiskClass, COUNT(p.VentureID) FROM range(1979, 1983) AS y(yr) CROSS JOIN (SELECT DISTINCT RiskClass FROM ventures) s LEFT JOIN ventures p ON CAST(SUBSTR(p.MeetingDate, 1, 4) AS INTEGER) = y.yr AND p.RiskClass = s.RiskClass GROUP BY y.yr, s.RiskClass",
             "tip": "The venture's category must equal the cell's category: p.RiskClass = s.RiskClass. Leave it out and every category in a year shows the same number.",
             "mistakes": [
                 {"fill": "p.RiskClass = p.RiskClass", "sql": "SELECT y.yr, s.RiskClass, COUNT(p.VentureID) FROM range(1979, 1983) AS y(yr) CROSS JOIN (SELECT DISTINCT RiskClass FROM ventures) s LEFT JOIN ventures p ON CAST(SUBSTR(p.MeetingDate, 1, 4) AS INTEGER) = y.yr AND p.RiskClass = p.RiskClass GROUP BY y.yr, s.RiskClass",
                  "say": "A venture's category always equals itself, so that test lets every venture of the year into every cell. Compare the venture's RiskClass with the grid's: the alias s."},
                 {"fill": "s.RiskClass = s.RiskClass", "sql": "SELECT y.yr, s.RiskClass, COUNT(p.VentureID) FROM range(1979, 1983) AS y(yr) CROSS JOIN (SELECT DISTINCT RiskClass FROM ventures) s LEFT JOIN ventures p ON CAST(SUBSTR(p.MeetingDate, 1, 4) AS INTEGER) = y.yr AND s.RiskClass = s.RiskClass GROUP BY y.yr, s.RiskClass",
                  "say": "That compares the grid with itself and says nothing about the venture. One side of the test must be p.RiskClass."},
             ]},
            {"id": "spine-lock", "kind": "value",
             "do": "For the wall planner: on a calendar from 1975 to 1986, in how many years was no venture approved that is both in Private ownership and of Scale Small? The year is the first four characters of MeetingDate in ventures. Type the number.",
             "sql": "SELECT COUNT(*) FROM range(1975, 1987) AS y(yr) WHERE NOT EXISTS (SELECT 1 FROM ventures p WHERE p.Ownership = 'Private' AND p.Scale = 'Small' AND CAST(SUBSTR(p.MeetingDate, 1, 4) AS INTEGER) = y.yr)",
             "tip": "The calendar LEFT JOIN ventures, with the year, Ownership and Scale tests all in ON; GROUP BY y.yr with COUNT(p.VentureID); then count the years that show 0. Mind both ends of the calendar.",
             "mistakes": [
                 {"sql": "SELECT COUNT(*) FROM range(1975, 1986) AS y(yr) WHERE NOT EXISTS (SELECT 1 FROM ventures p WHERE p.Ownership = 'Private' AND p.Scale = 'Small' AND CAST(SUBSTR(p.MeetingDate, 1, 4) AS INTEGER) = y.yr)",
                  "say": "Your calendar is shorter than the planner, which runs to 1986. range stops before its second number: count the rows it hands you."},
                 {"sql": "SELECT COUNT(DISTINCT SUBSTR(MeetingDate, 1, 4)) FROM ventures WHERE Ownership = 'Private' AND Scale = 'Small'",
                  "say": "That is the number of years that do have such a venture: the lines on the clerk's list. The cap wants the columns the list leaves out."},
                 {"sql": "SELECT COUNT(*) FROM (SELECT y.yr, COUNT(p.VentureID) AS n FROM range(1975, 1987) AS y(yr) LEFT JOIN ventures p ON CAST(SUBSTR(p.MeetingDate, 1, 4) AS INTEGER) = y.yr WHERE p.Ownership = 'Private' AND p.Scale = 'Small' GROUP BY y.yr) WHERE n = 0",
                  "say": "A planner with no empty column at all. Either one of the two tests was dropped, or the tests sat in WHERE, which throws the empty years away before anything is counted. Both belong in ON."},
             ]},
        ],
    },
    # ------------------------------------------------------------------ 22
    {
        "title": "Durations, and dates out of order",
        "say": "The loans dates are text, sometimes with a time on the end, and CAST(x AS DATE) turns one "
               "into a real date; a missing date stays NULL. (Lesson 14 cut the first ten characters "
               "out before casting. Both ways work and give the same date.) Subtract one real date from another and "
               "you get the number of days between them. month(d) gives the month as a number, and "
               "date_trunc('month', d) the first day of that month, which keeps the year. MEDIAN is "
               "the middle value, and a few very long durations move it far less than they move AVG. "
               "Before trusting a duration, count the pairs of dates that come the other way round: "
               "COUNT(*) FILTER (WHERE later < earlier).",
        "pattern": "SELECT CAST(end_text AS DATE) - CAST(start_text AS DATE) AS days FROM cabinet;\n"
                   "SELECT MEDIAN(days), ROUND(AVG(days), 1), COUNT(*) FILTER (WHERE days < 0) FROM durations;\n"
                   "SELECT month(CAST(date_text AS DATE)) AS m, COUNT(*) FROM cabinet GROUP BY m;",
        "demo": [
            {"sql": "SELECT LoanID, CAST(SentOn AS DATE) AS submitted, CAST(ApprovedOn AS DATE) AS approved, CAST(ApprovedOn AS DATE) - CAST(SentOn AS DATE) AS days FROM loans ORDER BY LoanID LIMIT 4",
             "note": "CAST made real dates out of the text, time suffix and all, and one date minus another gave a whole number of days."},
            {"sql": "SELECT ROUND(AVG(CAST(StartedOn AS DATE) - CAST(ApprovedOn AS DATE)), 1) AS average_days, MEDIAN(CAST(StartedOn AS DATE) - CAST(ApprovedOn AS DATE)) AS median_days FROM loans",
             "facts": {'r': 'SELECT CAST(ROUND(AVG(d) / MEDIAN(d)) AS INTEGER) FROM (SELECT CAST(StartedOn AS DATE) - CAST(ApprovedOn AS DATE) AS d FROM loans)'}, "assume": ['SELECT MEDIAN(d) > 0 AND ROUND(AVG(d) / MEDIAN(d)) >= 2 FROM (SELECT CAST(StartedOn AS DATE) - CAST(ApprovedOn AS DATE) AS d FROM loans)'],
             "note": "The same durations summarised twice, and on these records the average is about {r:word} times the median. The median is the middle loan; the average is pulled about by whatever sits at the far ends."},
        ],
        "quest": {
            "hook": "The night porter says the approval dates in the loans cabinet are not spread "
                    "evenly through the year: one month holds far more of them than any other. He would "
                    "like its number, from 1 to 12, so that he can take his leave in a different one. "
                    "He has also noticed that some pairs of dates in the cabinet do not come in the order "
                    "he expected. The cabinet records the dates and not the reasons. The stopwatch is "
                    "in the lost property box, behind a {lock_digits}-digit dial.",
            "lock": "The lost property box has a {lock_digits}-digit dial.",
            "item": "a stopwatch",
            "item_text": "Steel case, one button. It measures how long things take and offers no opinion on whether they happened in the right order.",
            "outro": "The box opens. The night porter books his leave, hands over the stopwatch, and times you to the stairs. On the desk upstairs there are now a stapler, a lamp, a calendar, a planner and a stopwatch, which is to say it looks as though somebody works there.",
        },
        "drills": [
            {"id": "dates-predict", "assume": ['SELECT COUNT(*) > 0 FROM loans WHERE SentOn IS NULL AND ApprovedOn IS NOT NULL'], "kind": "choice",
             "ask": "At least one starter loan has an ApprovedOn and no SentOn. What does this query show in its days column?",
             "show": "SELECT LoanID, CAST(ApprovedOn AS DATE) - CAST(SentOn AS DATE) AS days FROM loans WHERE SentOn IS NULL",
             "options": ["0", "NULL: a subtraction with a missing date has no answer", "An error, because NULL is not a date"],
             "answer": 1, "run": True,
             "why_not": {"A": "0 would be a claim that both dates fell on the same day. One of them is not known at all.", "C": "CAST does not object to a NULL: it hands the NULL back unchanged, and the subtraction carries on with it."},
             "why": "CAST leaves a NULL as NULL, and any arithmetic with a NULL in it comes out NULL. AVG and MEDIAN then skip that loan without saying so."},
            {"id": "dates-cast-blank", "kind": "blank",
             "do": "Starter loans of Type Shared: LoanID and the number of days from SentOn to ApprovedOn, as a whole number. Type the missing type name.",
             "template": "SELECT LoanID, CAST(ApprovedOn AS ____) - CAST(SentOn AS DATE) FROM loans WHERE Type = 'Shared'", "fill": "DATE",
             "sql": "SELECT LoanID, CAST(ApprovedOn AS DATE) - CAST(SentOn AS DATE) FROM loans WHERE Type = 'Shared'",
             "tip": "Four letters, and it is already in the query once. Two real dates subtract to a number of days."},
            {"id": "dates-median",
             "do": "Per Type of starter loan (Single, Shared): the Type, the median number of days from SentOn to ApprovedOn, and the average of the same rounded to 1 decimal. Cast both texts to DATE. Three columns.",
             "sql": "SELECT Type, MEDIAN(CAST(ApprovedOn AS DATE) - CAST(SentOn AS DATE)), ROUND(AVG(CAST(ApprovedOn AS DATE) - CAST(SentOn AS DATE)), 1) FROM loans GROUP BY Type",
             "tip": "The duration is CAST(ApprovedOn AS DATE) - CAST(SentOn AS DATE). Show MEDIAN( ... ) of it, then ROUND(AVG( ... ), 1) of it, and GROUP BY Type.",
             "mistakes": [
                 {"sql": "SELECT Type, MEDIAN(CAST(SentOn AS DATE) - CAST(ApprovedOn AS DATE)), ROUND(AVG(CAST(SentOn AS DATE) - CAST(ApprovedOn AS DATE)), 1) FROM loans GROUP BY Type",
                  "say": "Both figures are negative: the subtraction is the wrong way round. Later date minus earlier date, so ApprovedOn goes first."},
                 {"sql": "SELECT Type, ROUND(AVG(CAST(ApprovedOn AS DATE) - CAST(SentOn AS DATE)), 1), MEDIAN(CAST(ApprovedOn AS DATE) - CAST(SentOn AS DATE)) FROM loans GROUP BY Type",
                  "say": "The right figures with the last two columns swapped. Median second, average third."},
                 {"sql": "SELECT Type, MEDIAN(CAST(ApprovedOn AS DATE) - CAST(SentOn AS DATE)), AVG(CAST(ApprovedOn AS DATE) - CAST(SentOn AS DATE)) FROM loans GROUP BY Type",
                  "say": "The average is not rounded. Wrap it in ROUND( ... , 1)."},
             ]},
            {"id": "dates-backwards", "kind": "blank",
             "do": "The loans cabinet holds several dates for each loan, and they do not always fall in the order you might assume. One row, two numbers: the loans whose SignedOn is earlier than their ApprovedOn, then the loans whose StartedOn is earlier than their SignedOn. Each count carries its own test in a FILTER, and there is no WHERE. The first count is on the blackboard. Type the test of the second, in the same shape.",
             "template": "SELECT COUNT(*) FILTER (WHERE CAST(SignedOn AS DATE) < CAST(ApprovedOn AS DATE)), COUNT(*) FILTER (WHERE ____) FROM loans",
             "fill": "CAST(StartedOn AS DATE) < CAST(SignedOn AS DATE)",
             "sql": "SELECT COUNT(*) FILTER (WHERE CAST(SignedOn AS DATE) < CAST(ApprovedOn AS DATE)), COUNT(*) FILTER (WHERE CAST(StartedOn AS DATE) < CAST(SignedOn AS DATE)) FROM loans",
             "tip": "Copy the first test and change the two column names: CAST(StartedOn AS DATE) < CAST(SignedOn AS DATE). The date that should come later goes on the left of the <.",
             "mistakes": [
                 {"fill": "CAST(StartedOn AS DATE) > CAST(SignedOn AS DATE)", "sql": "SELECT COUNT(*) FILTER (WHERE CAST(SignedOn AS DATE) < CAST(ApprovedOn AS DATE)), COUNT(*) FILTER (WHERE CAST(StartedOn AS DATE) > CAST(SignedOn AS DATE)) FROM loans",
                  "say": "Those are the loans that started after signing, the order you would expect. The count wanted is of the ones the other way round: turn the sign."},
                 {"fill": "CAST(SignedOn AS DATE) < CAST(StartedOn AS DATE)", "sql": "SELECT COUNT(*) FILTER (WHERE CAST(SignedOn AS DATE) < CAST(ApprovedOn AS DATE)), COUNT(*) FILTER (WHERE CAST(SignedOn AS DATE) < CAST(StartedOn AS DATE)) FROM loans",
                  "say": "The two dates have changed places, so this counts signed before started: the expected order. StartedOn goes on the left of the <."},
                 {"fill": "CAST(SignedOn AS DATE) < CAST(ApprovedOn AS DATE)", "sql": "SELECT COUNT(*) FILTER (WHERE CAST(SignedOn AS DATE) < CAST(ApprovedOn AS DATE)), COUNT(*) FILTER (WHERE CAST(SignedOn AS DATE) < CAST(ApprovedOn AS DATE)) FROM loans",
                  "say": "That is the first test again, so both numbers would agree. The second pair of dates is StartedOn and SignedOn."},
             ]},
            {"id": "dates-trunc-predict", "kind": "choice",
             "ask": "DATE '1979-12-24' is a date written straight into the query: the word DATE in front of a text in quotes makes a real date of it, with no cabinet needed. month() and date_trunc both speak of months. The first column here shows 12. What does the second show?",
             "show": "SELECT month(DATE '1979-12-24') AS month_number, date_trunc('month', DATE '1979-12-24') AS month_start",
             "options": ["1979-12-01, the first day of that month", "12 again, the number of the month", "1979-12-31, the last day of that month"],
             "answer": 0, "run": True,
             "why_not": {"B": "12 is month()'s answer, in the first column. date_trunc does not hand back a number: it hands back a date.", "C": "Truncating cuts a date down, towards the start of the month. Nothing here moves a date forward."},
             "why": "date_trunc cuts a date down to the start of the unit you name, here the first of the month, shown with a midnight attached. Unlike month(), it keeps the year, so December 1979 and December 1981 stay in separate piles. month() hands back the bare number, 1 to 12, whatever the year."},
            {"id": "dates-month-1979",
             "do": "Starter loans whose ApprovedOn falls in 1979: the month of approval as a number from 1 to 12, and the number of loans approved in that month. Two columns, January first.",
             "sql": "SELECT month(CAST(ApprovedOn AS DATE)) AS m, COUNT(*) FROM loans WHERE year(CAST(ApprovedOn AS DATE)) = 1979 GROUP BY m ORDER BY m", "ordered": True,
             "tip": "month(CAST(ApprovedOn AS DATE)) AS m, with WHERE year(CAST(ApprovedOn AS DATE)) = 1979, then GROUP BY m ORDER BY m.",
             "mistakes": [
                 {"sql": "SELECT month(CAST(ApprovedOn AS DATE)) AS m, COUNT(*) FROM loans GROUP BY m ORDER BY m",
                  "say": "Those counts pool every year together. Keep 1979 only: WHERE year(CAST(ApprovedOn AS DATE)) = 1979."},
                 {"sql": "SELECT date_trunc('month', CAST(ApprovedOn AS DATE)) AS m, COUNT(*) FROM loans WHERE year(CAST(ApprovedOn AS DATE)) = 1979 GROUP BY m ORDER BY m",
                  "say": "The right counts, but the first column holds the first day of each month, a date, where a number from 1 to 12 was asked for. date_trunc keeps the year; month( ... ) hands back the bare number."},
                 {"sql": "SELECT SUBSTR(ApprovedOn, 6, 2) AS m, COUNT(*) FROM loans WHERE year(CAST(ApprovedOn AS DATE)) = 1979 GROUP BY m ORDER BY m",
                  "say": "The months came back as text such as '03'. month( ... ) on a real date gives a number."},
                 {"sql": "SELECT month(CAST(ApprovedOn AS DATE)) AS m, COUNT(*) FROM loans WHERE year(CAST(ApprovedOn AS DATE)) = 1979 GROUP BY m ORDER BY m DESC",
                  "say": "December came first. Drop the DESC."},
             ]},
            {"id": "dates-lock", "kind": "value",
             "do": "For the night porter: taking every starter loan in the cabinet, all years pooled, in which month of the year were the most loans approved (ApprovedOn)? Type the number of the month, from 1 to 12.",
             "sql": "SELECT month(CAST(ApprovedOn AS DATE)) AS m FROM loans GROUP BY m ORDER BY COUNT(*) DESC LIMIT 1",
             "tip": "SELECT month(CAST(ApprovedOn AS DATE)) AS m, COUNT(*) FROM loans GROUP BY m ORDER BY COUNT(*) DESC; and read the top row.",
             "mistakes": [
                 {"sql": "SELECT COUNT(*) FROM loans GROUP BY month(CAST(ApprovedOn AS DATE)) ORDER BY COUNT(*) DESC LIMIT 1",
                  "say": "That is how many loans the busiest month holds. The dial wants the month itself, not how full it is."},
                 {"sql": "SELECT month(CAST(ApprovedOn AS DATE)) AS m FROM loans GROUP BY m ORDER BY COUNT(*) LIMIT 1",
                  "say": "That is the quietest month: the sort ran smallest first. Add DESC, or read the other end of the list."},
                 {"sql": "SELECT month(CAST(SentOn AS DATE)) AS m FROM loans WHERE SentOn IS NOT NULL GROUP BY m ORDER BY COUNT(*) DESC LIMIT 1",
                  "say": "That is the busiest month for submissions. The night porter asked when loans were approved: ApprovedOn."},
             ]},
        ],
    },
]
