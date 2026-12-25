"""More lessons for the Training Room: lessons 23 to 27.

Same schema as the dicts in lessons.LESSONS. These five continue the second collection
(furnishing the desk upstairs): a letter opener, a rubber stamp, a paper chain, a family
of nesting trays, a magnifying glass.
"""

_TAGS = "tags AS (SELECT DISTINCT TagID, Label, ParentTagID FROM venture_tags)"

MORE = [
    # ------------------------------------------------------------------ 23
    {
        "title": "Taking text apart",
        "say": "split_part(text, '-', 1) cuts a text at every hyphen and hands back the first "
               "piece. string_split(text, ',') cuts it into a list of all the pieces, and unnest "
               "lays that list out as rows, one piece per row. Pieces keep any spaces they had, so "
               "TRIM them before you compare or group. regexp_extract(text, '[0-9]+') pulls out the "
               "first part that fits a pattern, here a run of digits. string_agg(column, ', ') goes "
               "the other way and glues many rows into one text.",
        "pattern": "SELECT split_part(reference, '-', 1) FROM cabinet;\n"
                   "SELECT id, unnest(string_split(list_text, ',')) AS piece FROM cabinet;\n"
                   "SELECT regexp_extract(reference, '[0-9]+') FROM cabinet;\n"
                   "SELECT kind, string_agg(name, ', ' ORDER BY name) FROM cabinet GROUP BY kind;",
        "demo": [
            {"sql": "SELECT AgreementRef, split_part(AgreementRef, '-', 1) AS first_piece, split_part(AgreementRef, '-', 3) AS third_piece FROM loans ORDER BY LoanID LIMIT 4",
             "note": "Each reference was cut at its hyphens. Piece 1 is the letters in front, piece 3 the digits at the end, and both are still text."},
            {"sql": "SELECT LoanID, unnest(string_split(Countries, ',')) AS country FROM loans WHERE LoanID = '8303-15208'",
             "assume": ["SELECT COUNT(*) = 1 FROM loans WHERE LoanID = '8303-15208' AND Countries = 'Fadelia,Reverba,Tuner Bay'"],
             "note": "This loan's Countries column is one text, 'Fadelia,Reverba,Tuner Bay'. string_split cut it at the commas and unnest gave each piece a row of its own."},
        ],
        "quest": {
            "hook": "The post room clerk has a sack of starter loan envelopes, and some are addressed "
                    "to a whole list of countries on a single line, commas and all. He needs the "
                    "letter opener, which lives in the drawer of the franking machine, and the drawer "
                    "has a {lock_digits}-digit dial set to the largest number of countries anybody ever fitted "
                    "on one envelope.",
            "lock": "The drawer of the franking machine has a {lock_digits}-digit dial.",
            "item": "a letter opener",
            "item_text": "Brass, blunt, and better with commas than with envelopes. You give it one thing and it hands you back several.",
            "outro": "The drawer slides out. The post room clerk slits one envelope with the letter opener, by way of demonstration, and then gives it to you, on the grounds that you are now the one who takes things apart.",
        },
        "drills": [
            {"id": "text-split-predict", "kind": "choice",
             "ask": "Agreement references in the loans cabinet look like MLI-SL-001. split_part cuts a text at every hyphen and hands back the piece whose number you give. What does this return?",
             "show": "SELECT split_part('MLI-SL-001', '-', 3) AS piece",
             "options": ["MLI", "001", "SL-001"],
             "answer": 1, "run": True,
             "why_not": {"A": "MLI is piece 1, the letters in front. The query asks for piece 3.", "C": "SL-001 would be everything after the first hyphen. split_part cuts at every hyphen and hands back a single piece."},
             "why": "Cut at each hyphen, the text falls into three pieces: MLI, RS and 001. Pieces are numbered from 1, so the third is 001. It is still text, zeros and all."},
            {"id": "text-split-blank", "kind": "blank",
             "do": "From loans, for the loans whose AgreementRef contains -SL-: LoanID, then the first piece of the reference, the letters before the first hyphen. Type the missing function name.",
             "template": "SELECT LoanID, ____(AgreementRef, '-', 1) FROM loans WHERE AgreementRef LIKE '%-SL-%'", "fill": "split_part",
             "sql": "SELECT LoanID, split_part(AgreementRef, '-', 1) FROM loans WHERE AgreementRef LIKE '%-SL-%'",
             "tip": "Two words joined by an underscore: split, then part."},
            {"id": "text-split-code-count",
             "do": "In loans, keep only the loans whose AgreementRef contains -SL- (a few references are written another way). Per first piece of the reference, the letters before the first hyphen: the piece, and the number of loans. Only pieces with 12 or more loans. Two columns.",
             "sql": "SELECT split_part(AgreementRef, '-', 1) AS code, COUNT(*) FROM loans WHERE AgreementRef LIKE '%-SL-%' GROUP BY code HAVING COUNT(*) >= 12",
             "tip": "split_part(AgreementRef, '-', 1) AS code, WHERE AgreementRef LIKE '%-SL-%', GROUP BY code, HAVING COUNT(*) >= 12.",
             "mistakes": [
                 {"sql": "SELECT split_part(AgreementRef, '-', 1) AS code, COUNT(*) FROM loans GROUP BY code HAVING COUNT(*) >= 12",
                  "say": "One of the rows is not a prefix at all. A reference with no hyphen in it is a single piece, so the whole text came back as piece 1. Keep only the references LIKE '%-SL-%' before grouping."},
                 {"sql": "SELECT split_part(AgreementRef, '-', 3) AS code, COUNT(*) FROM loans WHERE AgreementRef LIKE '%-SL-%' GROUP BY code HAVING COUNT(*) >= 12",
                  "say": "Those are the digits at the end of the reference. The letters in front are piece number 1."},
                 {"sql": "SELECT split_part(AgreementRef, '-', 1) AS code, COUNT(*) FROM loans WHERE AgreementRef LIKE '%-SL-%' GROUP BY code HAVING COUNT(*) > 12",
                  "say": "A piece with exactly 12 loans is missing. '12 or more' is >= 12."},
                 {"sql": "SELECT split_part(AgreementRef, '-', 1) AS code, COUNT(*) FROM loans WHERE AgreementRef LIKE '%-SL-%' GROUP BY code",
                  "say": "Every piece is listed, however few loans it has. Keep only the piles of 12 or more with HAVING."},
             ]},
            {"id": "text-split-regexp-blank", "kind": "blank",
             "do": "VentureRef in ventures is a run of capital letters followed by digits, like LV005 or QV012. How many ventures carry each run of letters? Two columns: the letters, the number of ventures. The pattern [A-Z]+ means one or more capital letters. Type the missing function name.",
             "template": "SELECT ____(VentureRef, '[A-Z]+') AS letters, COUNT(*) FROM ventures GROUP BY letters", "fill": "regexp_extract",
             "sql": "SELECT regexp_extract(VentureRef, '[A-Z]+') AS letters, COUNT(*) FROM ventures GROUP BY letters",
             "tip": "regexp, an underscore, and the word for pulling something out: extract."},
            {"id": "text-split-unnest-countries", "facts": {'g, lists': "SELECT COUNT(*), COUNT(*) FILTER (WHERE Countries LIKE '%,%') FROM loans"}, "assume": ["SELECT COUNT(*) FILTER (WHERE Countries LIKE '%,%') > 0 FROM loans"],
             "do": "The Countries column of loans holds a whole list in one text: country names separated by commas, with no spaces after the commas. {lists} of the {g} loans name more than one country. One row per loan and country: LoanID, then the country name. Leave out any loan whose Countries text is empty ('' rather than NULL): an empty text would still split into one empty piece.",
             "sql": "SELECT LoanID, unnest(string_split(Countries, ',')) FROM loans WHERE Countries <> ''",
             "tip": "SELECT LoanID, unnest(string_split(Countries, ',')) FROM loans WHERE Countries <> ''. Filter the text before splitting it, as here, or split in a WITH step and filter the pieces in the next one. A WHERE on the name you give the unnest, in the same SELECT, is refused: WHERE runs before the pieces exist.",
             "mistakes": [
                 {"sql": "SELECT LoanID, split_part(Countries, ',', 1) FROM loans WHERE Countries <> ''",
                  "say": "One row per loan: split_part hands back a single piece, so only the first country of each list is there. string_split makes the whole list, and unnest lays it out in rows."},
                 {"sql": "SELECT LoanID, Countries FROM loans WHERE Countries <> ''",
                  "say": "That is the text as it stands, lists and all. Cut it with string_split(Countries, ',') and wrap that in unnest( ... )."},
                 {"sql": "SELECT LoanID, string_split(Countries, ',') FROM loans WHERE Countries <> ''",
                  "say": "One row per loan, with the whole list in one cell. Wrap the string_split in unnest( ... ) to lay the pieces out, one row each."},
             ]},
            {"id": "text-split-ess-pieces", "facts": {'a': "SELECT COUNT(DISTINCT piece) FROM (SELECT unnest(string_split(RiskClass, '/')) AS piece FROM firms)", 'b': "SELECT COUNT(DISTINCT piece) FROM (SELECT TRIM(unnest(string_split(RiskClass, '/'))) AS piece FROM firms)"},
             "do": "RiskClass in firms holds one or two pieces separated by a slash, such as 'Fair / Punt 2', and the pieces keep the spaces that stood round the slash. Take every RiskClass apart at the slash, trim the pieces, and count: each different piece, and the number of firms that carry it. Two columns.",
             "sql": "WITH pieces AS (SELECT TRIM(unnest(string_split(RiskClass, '/'))) AS piece FROM firms) SELECT piece, COUNT(*) FROM pieces GROUP BY piece",
             "tip": "Step one: WITH pieces AS (SELECT TRIM(unnest(string_split(RiskClass, '/'))) AS piece FROM firms). Step two: SELECT piece, COUNT(*) FROM pieces GROUP BY piece.",
             "mistakes": [
                 {"sql": "WITH pieces AS (SELECT unnest(string_split(RiskClass, '/')) AS piece FROM firms) SELECT piece, COUNT(*) FROM pieces GROUP BY piece",
                  "say": "{a:Word} piles where there should be {b:word}. 'Fair ' with a space after it and 'Fair' without are two different texts to the cabinet. TRIM each piece before grouping."},
                 {"sql": "SELECT TRIM(split_part(RiskClass, '/', 1)) AS piece, COUNT(*) FROM firms GROUP BY piece",
                  "say": "That counts only the first piece of each RiskClass, so every second piece has gone uncounted. string_split and unnest give you all of them."},
                 {"sql": "SELECT RiskClass, COUNT(*) FROM firms GROUP BY RiskClass",
                  "say": "Those are the whole texts, slash included. Take them apart first: unnest(string_split(RiskClass, '/'))."},
             ]},
            {"id": "text-split-glue-predict", "facts": {'n, s': "SELECT COUNT(*), COUNT(*) - 1 FROM firms WHERE Country = 'Pixelhorn'"}, "assume": ["SELECT COUNT(*) >= 3 AND COUNT(*) = COUNT(ShortName) FROM firms WHERE Country = 'Pixelhorn'"], "kind": "choice",
             "ask": "Now the other way round. {n:Word} firms are based in Pixelhorn. string_agg is an aggregate, like SUM, except that it glues the texts of a pile together with a separator between them. How many rows does this query return?",
             "show": "SELECT Country, string_agg(ShortName, ' + ' ORDER BY ShortName) AS glued FROM firms WHERE Country = 'Pixelhorn' GROUP BY Country",
             "options": ["{n}: one per firm", "1: the {n:word} short names glued into a single text", "{s}: one for each separator"],
             "answer": 1, "run": True,
             "why_not": {"A": "{n:Word} rows is what there was before an aggregate squashed the pile. string_agg is an aggregate.", "C": "The separators end up inside the text, between the pieces. They get no rows of their own."},
             "why": "An aggregate squashes a pile into one row, and string_agg does it by gluing: {n:word} short names, {s:word} separators, one text. The ORDER BY inside the brackets settles the order of the pieces; without it the order is whatever the cabinet finds convenient."},
            {"id": "text-split-glue-codes",
             "do": "Your turn to glue. In countries, keep the countries that are both an island country (Island = 1) and on the first-call list (FirstCall = 1). Per Region: the Region, and the Code3 codes of those countries glued into one text, A to Z, separated by a comma and a space, like AAA, BBB. Two columns.",
             "sql": "SELECT Region, string_agg(Code3, ', ' ORDER BY Code3) FROM countries WHERE Island = 1 AND FirstCall = 1 GROUP BY Region",
             "tip": "string_agg(Code3, ', ' ORDER BY Code3) is an aggregate like SUM: it needs GROUP BY Region. The ORDER BY inside the brackets settles the order of the pieces.",
             "mistakes": [
                 {"sql": "SELECT Region, string_agg(Code3, ', ' ORDER BY Code3 DESC) FROM countries WHERE Island = 1 AND FirstCall = 1 GROUP BY Region",
                  "say": "The right codes, glued Z to A. Take the DESC out of the ORDER BY inside string_agg."},
                 {"sql": "SELECT Region, string_agg(Code3, ',' ORDER BY Code3) FROM countries WHERE Island = 1 AND FirstCall = 1 GROUP BY Region",
                  "say": "The codes are glued with a bare comma. The separator asked for is a comma and a space: ', '."},
                 {"sql": "SELECT Region, string_agg(CountryName, ', ' ORDER BY CountryName) FROM countries WHERE Island = 1 AND FirstCall = 1 GROUP BY Region",
                  "say": "Those are the names. The request is for the Code3 codes."},
                 {"sql": "SELECT Region, string_agg(Code3, ', ' ORDER BY Code3) FROM countries WHERE Island = 1 GROUP BY Region",
                  "say": "Every island country is in there. Keep only those that are also on the first-call list: AND FirstCall = 1."},
             ]},
            {"id": "text-split-lock", "kind": "value",
             "do": "For the drawer of the franking machine: in the loans cabinet, what is the largest number of countries named in a single Countries text? Type the number.",
             "sql": "SELECT MAX(len(string_split(Countries, ','))) FROM loans",
             "tip": "Take the lists apart as before, with LoanID beside each piece, as a WITH step; then count the rows per LoanID and sort the largest count to the top. A shortcut: len(string_split(Countries, ',')) counts the pieces of a list without laying them out. len is to a list what LENGTH is to a text: one counts pieces, the other characters.",
             "mistakes": [
                 {"sql": "SELECT MAX(LENGTH(Countries)) FROM loans",
                  "say": "That is the longest Countries text measured in characters. LENGTH counts letters; the dial wants pieces: split the text first, then count."},
                 {"sql": "SELECT MAX(LENGTH(Countries) - LENGTH(REPLACE(Countries, ',', ''))) FROM loans",
                  "say": "Those are the commas, not the pieces. Split the text at them and count what comes out."},
                 {"sql": "SELECT COUNT(*) FROM loan_countries GROUP BY CountryName ORDER BY COUNT(*) DESC LIMIT 1",
                  "say": "That is the largest number of loans naming one country: the pieces were counted per country. The dial wants them counted per loan, which is per LoanID."},
             ]},
        ],
    },
    # ------------------------------------------------------------------ 24
    {
        "title": "One row per thing: the latest, and no repeats",
        "say": "Many requests want one row per thing: each firm's latest venture, each tag "
               "once. Number the rows inside each pile with ROW_NUMBER() OVER (PARTITION BY thing "
               "ORDER BY date DESC) and keep number 1 with QUALIFY. If two rows can share the top "
               "date, add a tie-breaker to that ORDER BY, or the cabinet picks one as it pleases. "
               "arg_max(a, b) is a shortcut: the value of a on the row where b is largest. When the "
               "rows are exact repeats, SELECT DISTINCT is enough, and it turns a repeated list "
               "into a lookup with one row per item.",
        "pattern": "SELECT * FROM cabinet\n"
                   "QUALIFY ROW_NUMBER() OVER (\n"
                   "    PARTITION BY thing ORDER BY date_column DESC, tie_breaker DESC) = 1;\n"
                   "SELECT thing, arg_max(name, amount) FROM cabinet GROUP BY thing;\n"
                   "SELECT DISTINCT item_id, item_name FROM repeated_list;",
        "demo": [
            {"sql": "SELECT VentureRef, MeetingDate, HouseMoney, ROW_NUMBER() OVER (ORDER BY MeetingDate DESC, HouseMoney DESC) AS n FROM ventures WHERE LeadFirm = 'KITE' ORDER BY n",
             "facts": {'n': "SELECT COUNT(*) FROM ventures WHERE LeadFirm = 'KITE'"}, "assume": ["SELECT COUNT(*) = 2 FROM ventures WHERE LeadFirm = 'KITE' AND MeetingDate = (SELECT MAX(MeetingDate) FROM ventures WHERE LeadFirm = 'KITE')"],
             "note": "One firm's {n:word} ventures, numbered latest first. Two share the latest date, so the second sort key, the larger budget, decides which of them is number 1."},
            {"sql": "SELECT LeadFirm, VentureRef, MeetingDate FROM ventures WHERE LeadFirm IN ('ALMOND', 'KITE', 'LANTERN') QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate DESC, HouseMoney DESC) = 1 ORDER BY LeadFirm",
             "facts": {'n, k': "SELECT COUNT(*), COUNT(DISTINCT LeadFirm) FROM ventures WHERE LeadFirm IN ('ALMOND', 'KITE', 'LANTERN')"}, "assume": ["SELECT COUNT(*) > COUNT(DISTINCT LeadFirm) AND COUNT(DISTINCT LeadFirm) > 1 FROM ventures WHERE LeadFirm IN ('ALMOND', 'KITE', 'LANTERN')"],
             "note": "PARTITION BY started the numbering again for each firm, and QUALIFY kept each firm's number 1: {n:word} ventures went in, {k:word} rows came out."},
        ],
        "quest": {
            "hook": "The receptionist keeps the visitors' book, in which a firm signs once for "
                    "every venture it has had approved. He wants a short list for the front desk: "
                    "one line per firm, its latest venture and nothing else. His rubber stamp is "
                    "shut in the cash box, and the cash box has a {lock_digits}-digit dial.",
            "lock": "The receptionist's cash box has a {lock_digits}-digit dial.",
            "item": "a rubber stamp",
            "item_text": "The face reads ONE COPY ONLY. Somebody has stamped that on the lid of its box, twice.",
            "outro": "The cash box opens. The receptionist stamps his short list, once, and passes the stamp across the desk. He says he only ever needed it the one time.",
        },
        "drills": [
            {"id": "dedup-tie-predict", "facts": {'n, t': "SELECT COUNT(*), COUNT(*) FILTER (WHERE MeetingDate = (SELECT MAX(MeetingDate) FROM ventures WHERE LeadFirm = 'LANTERN')) FROM ventures WHERE LeadFirm = 'LANTERN'"}, "assume": ["SELECT COUNT(*) FILTER (WHERE MeetingDate = (SELECT MAX(MeetingDate) FROM ventures WHERE LeadFirm = 'LANTERN')) BETWEEN 2 AND COUNT(*) - 1 FROM ventures WHERE LeadFirm = 'LANTERN'"], "kind": "choice",
             "ask": "The firm LANTERN has {n} ventures, and {t:word} of them share its latest MeetingDate. How many rows does this query return?",
             "show": "SELECT LeadFirm, VentureRef, MeetingDate FROM ventures WHERE LeadFirm = 'LANTERN' QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate DESC) = 1",
             "options": ["{t}, one for each venture on the latest date", "1, and which of the {t:word} it is has not been settled", "{n}"],
             "answer": 1, "run": True,
             "why_not": {"A": "{t:Word} rows is what RANK would give, since equals share a number. ROW_NUMBER never hands out the same number twice.", "C": "{n} is every LANTERN venture. QUALIFY keeps only the rows numbered 1."},
             "why": "ROW_NUMBER never gives the same number twice, so exactly one row is number 1. Among rows level on MeetingDate the cabinet chooses as it likes, and may choose differently tomorrow. A second sort key settles it."},
            {"id": "dedup-tiebreak-blank", "kind": "blank",
             "do": "Each LeadFirm's latest venture from the ventures cabinet: LeadFirm, VentureRef, MeetingDate. Latest MeetingDate first, and where a firm has several ventures on that date, the one with the largest HouseMoney. Type the missing column name.",
             "template": "SELECT LeadFirm, VentureRef, MeetingDate FROM ventures QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate DESC, ____ DESC) = 1", "fill": "HouseMoney",
             "sql": "SELECT LeadFirm, VentureRef, MeetingDate FROM ventures QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate DESC, HouseMoney DESC) = 1",
             "tip": "The tie-breaker: the column that decides between two ventures of the same date."},
            {"id": "dedup-first-venture",
             "do": "Now each LeadFirm's first venture instead: the one with the earliest MeetingDate, and where a firm has several on that date, the VentureRef that comes first A to Z. From ventures: LeadFirm, VentureRef, MeetingDate. One row per firm.",
             "sql": "SELECT LeadFirm, VentureRef, MeetingDate FROM ventures QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate, VentureRef) = 1",
             "tip": "QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate, VentureRef) = 1. No DESC this time: earliest first. The second sort key is not optional: with MeetingDate alone, or with the shortcut arg_min(VentureRef, MeetingDate), a firm with two ventures on its first date gets whichever the cabinet picks, and the answer may change between one run and the next.",
             "mistakes": [
                 {"sql": "SELECT LeadFirm, VentureRef, MeetingDate FROM ventures QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate, HouseMoney DESC) = 1",
                  "say": "Where a firm has several ventures on its first date, this kept the one with the largest budget. That tie-breaker belonged to the last drill. This one asks for the VentureRef that comes first A to Z."},
                 {"sql": "SELECT LeadFirm, VentureRef, MeetingDate FROM ventures QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate, HouseMoney) = 1",
                  "say": "Where a firm has several ventures on its first date, this kept the one with the smallest budget. The tie-breaker asked for is the VentureRef that comes first A to Z."},
                 {"sql": "SELECT LeadFirm, VentureRef, MeetingDate FROM ventures QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate DESC, VentureRef) = 1",
                  "say": "Those are the latest ventures. For the first one, sort MeetingDate the ordinary way, earliest first: take the DESC off."},
                 {"sql": "SELECT LeadFirm, VentureRef, MeetingDate FROM ventures QUALIFY RANK() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate) = 1",
                  "say": "A few firms have more than one row. RANK gives every venture on the earliest date a 1. ROW_NUMBER with VentureRef as a second sort key keeps exactly one."},
                 {"sql": "SELECT LeadFirm, VentureRef, MeetingDate FROM ventures QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate, VentureRef DESC) = 1",
                  "say": "Where a firm has several ventures on its first date, this kept the last reference in the alphabet. The tie-breaker should run A to Z: no DESC on VentureRef."},
                 {"sql": "SELECT LeadFirm, MIN(VentureRef), MIN(MeetingDate) FROM ventures GROUP BY LeadFirm",
                  "say": "MIN was taken of each column separately, so the reference and the date on a row need not belong to the same venture. Number the rows and keep number 1, and the whole row stays together."},
             ]},
            {"id": "dedup-argmax-predict", "facts": {'n': "SELECT COUNT(*) FROM ventures WHERE LeadFirm = 'KITE'"}, "assume": ["SELECT arg_max(VentureRef, HouseMoney) <> MAX(VentureRef) AND COUNT(*) >= 2 FROM ventures WHERE LeadFirm = 'KITE'", "SELECT COUNT(*) = 1 FROM ventures WHERE LeadFirm = 'KITE' AND HouseMoney = (SELECT MAX(HouseMoney) FROM ventures WHERE LeadFirm = 'KITE')"], "kind": "choice",
             "ask": "A shortcut for the simplest cases. arg_max(a, b) hands back the value of a from the row where b is largest. The firm KITE has {n:word} ventures. MAX(VentureRef) is simply the last of their references in the alphabet. What does the its_ref column show?",
             "show": "SELECT MAX(HouseMoney) AS largest, arg_max(VentureRef, HouseMoney) AS its_ref, MAX(VentureRef) AS last_ref FROM ventures WHERE LeadFirm = 'KITE'",
             "options": ["The reference of the venture that holds the largest budget", "The last reference in the alphabet, the same as last_ref", "The largest budget once more: arg_max is another spelling of MAX"],
             "answer": 0, "run": True,
             "why_not": {"B": "last_ref and its_ref are worked out differently: MAX looks only at the references, while arg_max looks at the budgets and then fetches a reference.", "C": "MAX hands back the largest b itself. arg_max hands back something else from the row where that largest b sits."},
             "why": "arg_max found the row with the largest HouseMoney and brought back that row's VentureRef, so the amount and the reference in this result belong to the same venture. MAX(VentureRef) answers another question, and here it names another venture. One caution: if two rows tie for the largest b, arg_max picks between them as it pleases."},
            {"id": "dedup-argmax-meeting",
             "do": "Per meeting (column Meeting in ventures): Meeting, the largest HouseMoney approved at that meeting, and the VentureRef of the venture that amount belongs to. Three columns, one row per meeting.",
             "sql": "SELECT Meeting, MAX(HouseMoney), arg_max(VentureRef, HouseMoney) FROM ventures GROUP BY Meeting",
             "tip": "arg_max(VentureRef, HouseMoney) reads: the VentureRef on the row where HouseMoney is largest. It sits beside MAX(HouseMoney), with GROUP BY Meeting.",
             "broken": {"sql": "SELECT Meeting, MAX(HouseMoney), MAX(VentureRef) FROM ventures GROUP BY Meeting",
                        "note": "The receptionist's version. It runs. Ask what the largest of a column of references would be."},
             "mistakes": [
                 {"sql": "SELECT Meeting, MAX(HouseMoney), MAX(VentureRef) FROM ventures GROUP BY Meeting",
                  "say": "MAX(VentureRef) is the last reference in the alphabet at each meeting, which has nothing to do with the budget. arg_max(VentureRef, HouseMoney) fetches the reference from the row holding the largest budget."},
                 {"sql": "SELECT Meeting, MAX(HouseMoney), arg_max(HouseMoney, VentureRef) FROM ventures GROUP BY Meeting",
                  "say": "The two arguments are the wrong way round: that fetched the budget of the last reference in the alphabet. First the column you want back, then the column to take the largest of."},
                 {"sql": "SELECT Meeting, MAX(HouseMoney) FROM ventures GROUP BY Meeting",
                  "say": "The amounts are right, and nothing says whose they are. Add arg_max(VentureRef, HouseMoney) as the third column."},
             ]},
            {"id": "dedup-distinct-predict", "facts": {'n, tags, projs': 'SELECT COUNT(*), COUNT(DISTINCT TagID), COUNT(DISTINCT VentureID) FROM venture_tags'}, "assume": ['SELECT (SELECT COUNT(*) FROM (SELECT DISTINCT VentureID, TagID, Label, ParentTagID FROM venture_tags)) = (SELECT COUNT(*) FROM venture_tags)', 'SELECT (SELECT COUNT(*) FROM (SELECT DISTINCT TagID, Label, ParentTagID FROM venture_tags)) = (SELECT COUNT(DISTINCT TagID) FROM venture_tags)'], "kind": "choice",
             "ask": "When the repeats are exact copies, DISTINCT is enough. venture_tags holds {n} records: one for every tag on every venture, {tags} different tags on {projs} ventures, and no venture carries the same tag twice. The inner query here asks for the different rows of four columns; the outer one counts them. What is the count?",
             "show": "SELECT COUNT(*) FROM (SELECT DISTINCT VentureID, TagID, Label, ParentTagID FROM venture_tags)",
             "options": ["{tags}: one row per tag", "{projs}: one row per venture", "{n}: nothing was removed"],
             "answer": 2, "run": True,
             "why_not": {"A": "{tags} is what the lookup should have, and it would take leaving VentureID out to get there. With the venture in the row, two records of the same tag are no longer copies of each other.", "B": "DISTINCT does not pick a column to keep one of. It compares whole rows, and a venture with twelve tags has twelve different rows."},
             "why": "DISTINCT throws a row away only when another row matches it in every column shown. With VentureID there, no two rows are alike, so all {n} stay. Leave the venture out, SELECT DISTINCT TagID, Label, ParentTagID FROM venture_tags, and the repeats collapse into a lookup of {tags} rows, one per tag. Lesson 26 begins from exactly that."},
            {"id": "dedup-latest-per-country",
             "do": "From the country desk: 'For every country a venture reaches, which venture is the most recent?' venture_countries has CountryName and shares VentureID with ventures. Hand back two columns: CountryName, and the VentureRef of the venture with the latest MeetingDate among those reaching it; if several share that date, the one with the largest HouseMoney. One row per country.",
             "sql": "SELECT pc.CountryName, p.VentureRef FROM venture_countries pc JOIN ventures p ON p.VentureID = pc.VentureID QUALIFY ROW_NUMBER() OVER (PARTITION BY pc.CountryName ORDER BY p.MeetingDate DESC, p.HouseMoney DESC) = 1",
             "tip": "Join the two cabinets on VentureID, then QUALIFY ROW_NUMBER() OVER (PARTITION BY pc.CountryName ORDER BY p.MeetingDate DESC, p.HouseMoney DESC) = 1. arg_max(p.VentureRef, p.MeetingDate) looks shorter, but ventures approved at the same meeting share a date, and arg_max would pick between them as it pleases. The second sort key is what settles it.",
             "mistakes": [
                 {"sql": "SELECT pc.CountryName, MAX(p.VentureRef) FROM venture_countries pc JOIN ventures p ON p.VentureID = pc.VentureID GROUP BY pc.CountryName",
                  "say": "MAX(p.VentureRef) is the last reference in the alphabet among a country's ventures, which is not always the most recent one. Number the rows by date, latest first, and keep number 1."},
                 {"sql": "SELECT pc.CountryName, p.VentureRef FROM venture_countries pc JOIN ventures p ON p.VentureID = pc.VentureID QUALIFY RANK() OVER (PARTITION BY pc.CountryName ORDER BY p.MeetingDate DESC) = 1",
                  "say": "Some countries appear more than once: RANK gave a 1 to every venture on the latest date. Use ROW_NUMBER, with HouseMoney DESC as the second sort key."},
                 {"sql": "SELECT pc.CountryName, p.VentureRef FROM venture_countries pc JOIN ventures p ON p.VentureID = pc.VentureID QUALIFY ROW_NUMBER() OVER (PARTITION BY pc.CountryName ORDER BY p.MeetingDate DESC, p.HouseMoney) = 1",
                  "say": "Where several ventures share a country's latest date, this kept the smallest of them. The tie-breaker should run largest first: HouseMoney DESC."},
                 {"sql": "SELECT pc.CountryName, p.VentureRef FROM venture_countries pc JOIN ventures p ON p.VentureID = pc.VentureID QUALIFY ROW_NUMBER() OVER (PARTITION BY pc.CountryName ORDER BY p.MeetingDate, p.HouseMoney DESC) = 1",
                  "say": "Those are the earliest ventures. 'Most recent' wants MeetingDate DESC."},
             ]},
            {"id": "dedup-lock", "kind": "value",
             "do": "For the front desk list: keep one venture per LeadFirm in the ventures cabinet, its latest by MeetingDate, and where a firm has several on that date, the one with the largest HouseMoney. How many of the ventures you kept have the Scale Large? Type the number.",
             "sql": "SELECT COUNT(*) FROM (SELECT Scale FROM ventures QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate DESC, HouseMoney DESC) = 1) WHERE Scale = 'Large'",
             "tip": "Make the short list a WITH step: SELECT LeadFirm, Scale FROM ventures QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate DESC, HouseMoney DESC) = 1. Then count its rows WHERE Scale = 'Large'. Filter after keeping, not before.",
             "mistakes": [
                 {"sql": "SELECT COUNT(*) FROM (SELECT Scale FROM ventures WHERE Scale = 'Large' QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate DESC, HouseMoney DESC) = 1)",
                  "say": "You filtered before keeping. That is the number of firms with a Large venture of any date. Keep each firm's latest venture first, whatever its size, and only then ask how many of those are Large."},
                 {"sql": "SELECT COUNT(*) FROM ventures WHERE Scale = 'Large'",
                  "say": "That is every Large venture in the cabinet. The front desk list has one line per firm: its latest venture and nothing else."},
                 {"sql": "SELECT COUNT(*) FROM (SELECT Scale FROM ventures QUALIFY ROW_NUMBER() OVER (PARTITION BY LeadFirm ORDER BY MeetingDate, HouseMoney DESC) = 1) WHERE Scale = 'Large'",
                  "say": "Those are each firm's first ventures: MeetingDate was sorted earliest first. The latest wants MeetingDate DESC."},
             ]},
        ],
    },
    # ------------------------------------------------------------------ 25
    {
        "title": "Runs and gaps: unbroken stretches of years",
        "say": "A run is an unbroken stretch: years that follow one another with none missing. "
               "The trick is to number the years in order with ROW_NUMBER() and subtract that "
               "number from the year. Inside a run both go up by one at each step, so the "
               "difference stays the same; after a gap it jumps. That difference is a label for the "
               "run: GROUP BY it, and COUNT(*) is the run's length, MIN and MAX its first and last "
               "year. Start from one row per year, which usually means DISTINCT.",
        "pattern": "WITH yrs AS (SELECT DISTINCT year_column AS yr FROM cabinet),\n"
                   "labelled AS (SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs)\n"
                   "SELECT MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY run_label;",
        "demo": [
            {"sql": "WITH yrs AS (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Punt 1') SELECT yr, ROW_NUMBER() OVER (ORDER BY yr) AS n, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs ORDER BY yr",
             "assume": ["SELECT COUNT(DISTINCT yr - n) = 2 AND MIN(yr - n) = 1977 AND MAX(yr - n) = 1978 AND COUNT(*) FILTER (WHERE yr = 1985) = 0 FROM (SELECT yr, ROW_NUMBER() OVER (ORDER BY yr) AS n FROM (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Punt 1'))"],
             "note": "The years in which a venture with RiskClass 'Punt 1' was approved. 1985 is missing: before it the year minus its number is always 1977, after it 1978. Each run has its own label."},
            {"sql": "WITH yrs AS (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Punt 1'), labelled AS (SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs) SELECT MIN(yr) AS first_year, MAX(yr) AS last_year, COUNT(*) AS run_length FROM labelled GROUP BY run_label ORDER BY first_year",
             "facts": {'rows, runs': "SELECT COUNT(*), COUNT(DISTINCT yr - n) FROM (SELECT yr, ROW_NUMBER() OVER (ORDER BY yr) AS n FROM (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Punt 1'))"}, "assume": ["SELECT COUNT(DISTINCT yr - n) >= 2 AND COUNT(*) > COUNT(DISTINCT yr - n) FROM (SELECT yr, ROW_NUMBER() OVER (ORDER BY yr) AS n FROM (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Punt 1'))"],
             "note": "The same years, grouped by their label: {rows:word} rows became {runs:word} runs, each with its first year, last year and length. A year standing alone is a run of 1."},
        ],
        "quest": {
            "hook": "The caretaker is making paper chains, one for each country: a link for every "
                    "year in which a venture reaching it was approved, and a break wherever a year "
                    "is missing. He means to hang the longest unbroken piece over the basement door "
                    "and cannot tell whose it is. The drawing pins are in a tin with a letter lock, "
                    "set to that country's name.",
            "lock": "The caretaker's tin of drawing pins opens to a country's name.",
            "item": "a paper chain",
            "item_text": "Coloured paper, one link per year, no link missing. It is an offcut, and still longer than your desk.",
            "outro": "The tin opens. The caretaker pins the long chain over the door, steps back, straightens it by one link, and hands you an offcut for the desk upstairs.",
        },
        "drills": [
            {"id": "runs-label-predict", "kind": "choice",
             "ask": "Ventures were approved in 1976, 1977, 1978, 1981 and 1982. Number those years 1 to 5 in order, and subtract each number from its year. What are the five results?",
             "options": ["1975, 1975, 1975, 1977, 1977", "1, 1, 1, 2, 2", "1975, 1976, 1977, 1978, 1979"],
             "answer": 0,
             "why_not": {"B": "Those look like run numbers, which would be convenient. Year minus position is a much larger figure: begin with 1976 - 1.", "C": "That takes 1 off every year. The position goes up as you go: 1, 2, 3, 4, 5."},
             "why": "1976 - 1, 1977 - 2 and 1978 - 3 are all 1975. Then two years are skipped while the numbering carries on, so 1981 - 4 and 1982 - 5 are both 1977. Same result, same run."},
            {"id": "runs-label-blank", "kind": "blank",
             "do": "The years in which a venture with RiskClass 'Bold' was approved, each with its run label: the year, then the year minus its position in the list. Two columns, earliest year first. Type the missing function, brackets included.",
             "template": "WITH yrs AS (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Bold') SELECT yr, yr - ____ OVER (ORDER BY yr) AS run_label FROM yrs ORDER BY yr", "fill": "ROW_NUMBER()",
             "sql": "WITH yrs AS (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Bold') SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs ORDER BY yr", "ordered": True,
             "tip": "The function that numbers rows 1, 2, 3: ROW_NUMBER()."},
            {"id": "runs-distinct-first", "kind": "blank",
             "do": "The labels, folded into runs: group by the label, and each pile is one run. Runs of years in which a Public venture with the Leisure trade was approved. One row per run, three columns: first year, last year, number of years. The caretaker tried it and his chain came out in dozens of scraps, most of them a single year: several ventures are approved in the same year, and the trick needs one row per year. One word is missing from his first step.",
             "template": "WITH yrs AS (SELECT ____ year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE Ownership = 'Public' AND Trade = 'Leisure'), labelled AS (SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs) SELECT MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY run_label", "fill": "DISTINCT",
             "sql": "WITH yrs AS (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE Ownership = 'Public' AND Trade = 'Leisure'), labelled AS (SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs) SELECT MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY run_label",
             "tip": "Without it a year appears once per venture: the numbering goes up while the year stands still, and the labels fall apart. The word that removes repeated rows, straight after SELECT: DISTINCT.",
             "mistakes": [
                 {"fill": "ALL", "sql": "WITH yrs AS (SELECT ALL year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE Ownership = 'Public' AND Trade = 'Leisure'), labelled AS (SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs) SELECT MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY run_label",
                  "say": "SELECT ALL keeps every row, repeats included, which is what the caretaker had already. The word wanted throws the repeats away."},
             ]},
            {"id": "runs-category-a",
             "do": "Now one from scratch, on the Bold years of two drills back. Step yrs: the different years of MeetingDate among ventures whose RiskClass is 'Bold'. Step labelled: each year with its run label. Then group by the label. One row per run, three columns: first year, last year, number of years. Any order.",
             "sql": "WITH yrs AS (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Bold'), labelled AS (SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs) SELECT MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY run_label",
             "tip": "Two steps. yrs: SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Bold'. labelled: SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs. Then SELECT MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY run_label.",
             "mistakes": [
                 {"sql": "WITH yrs AS (SELECT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Bold'), labelled AS (SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs) SELECT MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY run_label",
                  "say": "The caretaker's mistake again: the first step has one row per venture, so a year appears several times and the labels fall apart. SELECT DISTINCT in the first step."},
                 {"sql": "WITH yrs AS (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Bold'), labelled AS (SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs) SELECT MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY yr",
                  "say": "One row per year, each a run of length 1. Group by run_label, not by yr: the label is what the years of a run have in common."},
                 {"sql": "WITH yrs AS (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Bold') SELECT MIN(yr), MAX(yr), COUNT(*) FROM yrs",
                  "say": "A single row from the first year to the last, as if nothing were missing in between. Label the years first, and group by the label."},
                 {"sql": "WITH yrs AS (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Bold'), labelled AS (SELECT yr, yr - ROW_NUMBER() OVER (ORDER BY yr) AS run_label FROM yrs) SELECT MIN(yr), COUNT(*) FROM labelled GROUP BY run_label",
                  "say": "Two columns of the three. Add MAX(yr), the last year of the run, in the middle."},
             ]},
            {"id": "runs-gaps-predict", "assume": ["SELECT MIN(yr) = 1975 AND MIN(yr) FILTER (WHERE yr > 1975) = 1978 FROM (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Punt 3')"], "kind": "choice",
             "ask": "Now the gaps themselves. Ventures with the RiskClass 'Punt 3' were first approved in 1975 and next in 1978, with further gaps after that. LAG(yr) fetches the previous year on the list. What does the skipped column show on the 1978 row?",
             "show": "WITH yrs AS (SELECT DISTINCT year(CAST(MeetingDate AS DATE)) AS yr FROM ventures WHERE RiskClass = 'Punt 3') SELECT yr, yr - LAG(yr) OVER (ORDER BY yr) - 1 AS skipped FROM yrs ORDER BY yr",
             "options": ["3", "2", "NULL"],
             "answer": 1, "run": True,
             "why_not": {"A": "3 is the distance from 1975 to 1978, which is yr - LAG(yr). The query takes one more off, because the years skipped lie between the two.", "C": "NULL belongs to the 1975 row, which has no year before it. 1978 has one."},
             "why": "1978 - 1975 - 1 is 2: the years 1976 and 1977 were skipped. The distance between two years is always one more than the number of years missing between them, and forgetting the - 1 is the usual slip. A 0 in this column would mean no gap at all."},
            {"id": "runs-per-country", "kind": "blank",
             "do": "From the starter loans desk: 'Which countries had a starter loan approved eight or more years in a row?' One row per run of 8 years or more, four columns: CountryName, first year, last year, number of years. The first step now keeps one row per country and year, and the last groups by country and label. As it stands the query finds nothing: the years of every country are numbered in one long line, so no country's label holds still. Type what is missing inside OVER, so that each country's years are numbered separately.",
             "template": "WITH yrs AS (SELECT DISTINCT rc.CountryName, year(CAST(r.ApprovedOn AS DATE)) AS yr FROM loans r JOIN loan_countries rc ON rc.LoanID = r.LoanID), labelled AS (SELECT CountryName, yr, yr - ROW_NUMBER() OVER (____ ORDER BY yr) AS run_label FROM yrs) SELECT CountryName, MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY CountryName, run_label HAVING COUNT(*) >= 8", "fill": "PARTITION BY CountryName",
             "sql": "WITH yrs AS (SELECT DISTINCT rc.CountryName, year(CAST(r.ApprovedOn AS DATE)) AS yr FROM loans r JOIN loan_countries rc ON rc.LoanID = r.LoanID), labelled AS (SELECT CountryName, yr, yr - ROW_NUMBER() OVER (PARTITION BY CountryName ORDER BY yr) AS run_label FROM yrs) SELECT CountryName, MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY CountryName, run_label HAVING COUNT(*) >= 8",
             "tip": "Lesson 19: PARTITION BY makes the piles, and the numbering starts again in each. Here a pile is a country: PARTITION BY CountryName.",
             "mistakes": [
                 {"fill": "PARTITION BY yr", "sql": "WITH yrs AS (SELECT DISTINCT rc.CountryName, year(CAST(r.ApprovedOn AS DATE)) AS yr FROM loans r JOIN loan_countries rc ON rc.LoanID = r.LoanID), labelled AS (SELECT CountryName, yr, yr - ROW_NUMBER() OVER (PARTITION BY yr ORDER BY yr) AS run_label FROM yrs) SELECT CountryName, MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY CountryName, run_label HAVING COUNT(*) >= 8",
                  "say": "That makes a pile of each year, with every country that has it inside. A country's years must be numbered 1, 2, 3 in a pile of their own: the pile is the country."},
                 {"fill": "PARTITION BY CountryName, yr", "sql": "WITH yrs AS (SELECT DISTINCT rc.CountryName, year(CAST(r.ApprovedOn AS DATE)) AS yr FROM loans r JOIN loan_countries rc ON rc.LoanID = r.LoanID), labelled AS (SELECT CountryName, yr, yr - ROW_NUMBER() OVER (PARTITION BY CountryName, yr ORDER BY yr) AS run_label FROM yrs) SELECT CountryName, MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY CountryName, run_label HAVING COUNT(*) >= 8",
                  "say": "Now every country and year is a pile of one, each numbered 1, so the label is the year minus 1 and no two years share it. Partition by the country alone."},
                 {"fill": "GROUP BY CountryName", "sql": "WITH yrs AS (SELECT DISTINCT rc.CountryName, year(CAST(r.ApprovedOn AS DATE)) AS yr FROM loans r JOIN loan_countries rc ON rc.LoanID = r.LoanID), labelled AS (SELECT CountryName, yr, yr - ROW_NUMBER() OVER (GROUP BY CountryName ORDER BY yr) AS run_label FROM yrs) SELECT CountryName, MIN(yr), MAX(yr), COUNT(*) FROM labelled GROUP BY CountryName, run_label HAVING COUNT(*) >= 8",
                  "say": "GROUP BY belongs to the outer query and squashes rows. Inside OVER the word for making piles is PARTITION BY."},
             ]},
            {"id": "runs-lock", "kind": "value",
             "do": "For the caretaker: ventures has MeetingDate, and shares VentureID with venture_countries, which has CountryName. A country has a link for every year in which at least one venture reaching it was approved. Which country has the longest unbroken run of such years? Type its CountryName.",
             "sql": "WITH yrs AS (SELECT DISTINCT pc.CountryName, year(CAST(p.MeetingDate AS DATE)) AS yr FROM ventures p JOIN venture_countries pc ON pc.VentureID = p.VentureID), labelled AS (SELECT CountryName, yr, yr - ROW_NUMBER() OVER (PARTITION BY CountryName ORDER BY yr) AS run_label FROM yrs) SELECT CountryName FROM labelled GROUP BY CountryName, run_label ORDER BY COUNT(*) DESC LIMIT 1",
             "tip": "The loans query again with other cabinets. yrs: SELECT DISTINCT pc.CountryName, year(CAST(p.MeetingDate AS DATE)) AS yr FROM ventures p JOIN venture_countries pc ON pc.VentureID = p.VentureID. Label per country, GROUP BY CountryName, run_label, and ORDER BY COUNT(*) DESC to bring the longest run to the top.",
             "mistakes": [
                 {"sql": "WITH yrs AS (SELECT pc.CountryName, year(CAST(p.MeetingDate AS DATE)) AS yr FROM ventures p JOIN venture_countries pc ON pc.VentureID = p.VentureID), labelled AS (SELECT CountryName, yr, yr - ROW_NUMBER() OVER (PARTITION BY CountryName ORDER BY yr) AS run_label FROM yrs) SELECT CountryName FROM labelled GROUP BY CountryName, run_label ORDER BY COUNT(*) DESC LIMIT 1",
                  "say": "That chain has a link per venture, not per year. A year with several ventures was counted several times, and the labels came apart around it. One row per country and year first: DISTINCT."},
                 {"sql": "SELECT pc.CountryName FROM ventures p JOIN venture_countries pc ON pc.VentureID = p.VentureID GROUP BY pc.CountryName ORDER BY COUNT(DISTINCT year(CAST(p.MeetingDate AS DATE))) DESC, pc.CountryName LIMIT 1",
                  "say": "That country has as many years as any, and more ventures than any, counted altogether with the gaps ignored. The caretaker wants the longest piece with no link missing: label the runs, then measure them."},
             ]},
        ],
    },
    # ------------------------------------------------------------------ 26
    {
        "title": "Parents and children: a cabinet joined to itself",
        "say": "A cabinet can be joined to itself: give it two aliases and treat them as two "
               "cabinets. In venture_tags and loan_topics each tag has a TagID and a ParentTagID, so joining "
               "child.ParentTagID to parent.TagID puts every tag beside its parent. To go down more "
               "than one step use WITH RECURSIVE: a first SELECT picks the starting rows, then "
               "after UNION ALL a second SELECT joins the cabinet to the rows found so far, and "
               "that repeats until nothing new turns up. Carry a counter, 0 at the start and + 1 "
               "each round, to know the depth.",
        "pattern": "SELECT child.name, parent.name\n"
                   "FROM cabinet child JOIN cabinet parent ON parent.id = child.parent_id;\n\n"
                   "WITH RECURSIVE tree AS (\n"
                   "    SELECT id, name, 0 AS depth FROM cabinet WHERE name = 'start here'\n"
                   "    UNION ALL\n"
                   "    SELECT c.id, c.name, tree.depth + 1\n"
                   "    FROM cabinet c JOIN tree ON c.parent_id = tree.id\n"
                   ")\n"
                   "SELECT name, depth FROM tree;",
        "demo": [
            {"sql": "SELECT a.ShortName, b.ShortName AS same_country FROM firms a JOIN firms b ON b.Country = a.Country AND a.ShortName < b.ShortName WHERE a.Country = 'Pixelhorn' ORDER BY a.ShortName, b.ShortName",
             "note": "firms joined to itself, under the aliases a and b: every pair of firms based in the same country. The test a.ShortName < b.ShortName keeps each pair once and stops a firm pairing with itself."},
            {"sql": "WITH RECURSIVE " + _TAGS + ", tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Hair and clothes' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT Label, depth FROM tree ORDER BY depth, Label",
             "note": "Read it in three parts. tags: one row per tag. tree, first SELECT: the starting tag, depth 0. tree, second SELECT: every tag whose parent is already in tree, one deeper. It ran until a round found no more children."},
        ],
        "quest": {
            "hook": "The archivist of the second shelf files tags in trays, and trays inside "
                    "other trays, to no depth anyone has measured. Before she lifts the tray "
                    "labelled 'Things with plugs' she would like to know how many trays "
                    "are sitting inside it, counting the ones inside those. The tray cupboard has a "
                    "{lock_digits}-digit dial.",
            "lock": "The tray cupboard on the second shelf has a {lock_digits}-digit dial.",
            "item": "a family of nesting trays",
            "item_text": "Four trays, each sitting inside the next. The smallest holds one paper clip and is, strictly speaking, a great-grandchild.",
            "outro": "The cupboard opens. The archivist lifts the big tray with both hands, unsurprised by its weight, and gives you a spare family of four: parent, child, grandchild, and one too small to be much use.",
        },
        "drills": [
            {"id": "tree-pairs-predict", "facts": {'n, pairs, sq': "SELECT COUNT(*), COUNT(*) * (COUNT(*) - 1) // 2, COUNT(*) * COUNT(*) FROM firms WHERE Country = 'Pixelhorn'"}, "assume": ["SELECT COUNT(*) >= 3 AND COUNT(*) = COUNT(ShortName) FROM firms WHERE Country = 'Pixelhorn'"], "kind": "choice",
             "ask": "{n:Word} firms are based in Pixelhorn. This query joins firms to itself on Country, with no other test. What does it count?",
             "show": "SELECT COUNT(*) FROM firms a JOIN firms b ON b.Country = a.Country WHERE a.Country = 'Pixelhorn'",
             "options": ["{n}", "{pairs}", "{sq}"],
             "answer": 2, "run": True,
             "why_not": {"A": "{n} would be each firm beside itself and nobody else. The join puts each of them beside all {n:word}.", "B": "{pairs} is the number of pairs once each pair is kept once and nobody is paired with themselves. This query has no such test."},
             "why": "Each of the {n:word} meets each of the {n:word}, itself included: {n} x {n}. Adding a.ShortName < b.ShortName to the ON keeps each pair once, in one order only, which leaves {pairs}."},
            {"id": "tree-parent-blank", "kind": "blank",
             "do": "loan_topics has TagID, Label and ParentTagID, repeated for every loan. Working from one row per tag, show each tag beside its parent: the child's Label, then the parent's Label. Tags whose parent is not in the cabinet drop out. Type the missing column name.",
             "template": "WITH tags AS (SELECT DISTINCT TagID, Label, ParentTagID FROM loan_topics) SELECT child.Label, parent.Label FROM tags child JOIN tags parent ON parent.TagID = child.____", "fill": "ParentTagID",
             "sql": "WITH tags AS (SELECT DISTINCT TagID, Label, ParentTagID FROM loan_topics) SELECT child.Label, parent.Label FROM tags child JOIN tags parent ON parent.TagID = child.ParentTagID",
             "tip": "The child's column that holds its parent's TagID."},
            {"id": "tree-children-rental",
             "do": "venture_tags repeats each tag on every venture that carries it, so begin with one row per tag: WITH tags AS (SELECT DISTINCT TagID, Label, ParentTagID FROM venture_tags). Join tags to itself and list the Label of every tag whose parent is the tag labelled 'Kitchen gadgets'. One column.",
             "sql": "WITH " + _TAGS + " SELECT child.Label FROM tags child JOIN tags parent ON parent.TagID = child.ParentTagID WHERE parent.Label = 'Kitchen gadgets'",
             "tip": "After the WITH step: SELECT child.Label FROM tags child JOIN tags parent ON parent.TagID = child.ParentTagID WHERE parent.Label = 'Kitchen gadgets'.",
             "mistakes": [
                 {"sql": "SELECT child.Label FROM venture_tags child JOIN venture_tags parent ON parent.TagID = child.ParentTagID WHERE parent.Label = 'Kitchen gadgets'",
                  "say": "Far too many rows for so few children: the repeated list was joined to itself, so every copy of a child met every copy of the parent. Start from the WITH step that keeps one row per tag."},
                 {"sql": "WITH " + _TAGS + " SELECT parent.Label FROM tags child JOIN tags parent ON parent.TagID = child.ParentTagID WHERE child.Label = 'Kitchen gadgets'",
                  "say": "That went up, not down: it is the parent of 'Kitchen gadgets'. Put the test on parent.Label and show child.Label."},
                 {"sql": "WITH " + _TAGS + " SELECT Label FROM tags WHERE Label = 'Kitchen gadgets'",
                  "say": "That is the tag itself. Its children are the tags whose ParentTagID equals its TagID, which takes a join of tags to itself."},
             ]},
            {"id": "tree-recursive-blank", "kind": "blank",
             "do": "The worked example again, from another starting tag in venture_tags: 'Nights out', and every tag at any depth beneath it. Label and depth; the starting tag itself is there at depth 0. The second SELECT must link each tag to a row already found. Type the missing piece.",
             "template": "WITH RECURSIVE " + _TAGS + ", tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Nights out' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = ____) SELECT Label, depth FROM tree", "fill": "tree.TagID",
             "sql": "WITH RECURSIVE " + _TAGS + ", tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Nights out' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT Label, depth FROM tree",
             "tip": "A tag belongs in the next round if its parent is a row already in tree. Whose TagID, then? tree.TagID."},
            {"id": "tree-walk-up-predict", "assume": ["SELECT COUNT(*) = 4 FROM (WITH RECURSIVE tags AS (SELECT DISTINCT TagID, Label, ParentTagID FROM venture_tags), up AS (SELECT TagID, Label, ParentTagID, 0 AS steps FROM tags WHERE Label = 'egg timers' UNION ALL SELECT t.TagID, t.Label, t.ParentTagID, up.steps + 1 FROM tags t JOIN up ON t.TagID = up.ParentTagID) SELECT Label, steps FROM up)", "SELECT COUNT(*) = 0 FROM venture_tags c JOIN venture_tags p ON c.ParentTagID = p.TagID WHERE p.Label = 'egg timers'"], "kind": "choice",
             "ask": "Recursion climbs as readily as it descends. Read the last ON of this query: it has been turned round, so the next row is the tag whose TagID is the current row's ParentTagID. That is why the step, here called up, carries ParentTagID along in both of its SELECTs. The tag 'egg timers' has nothing beneath it and three tags above it, one over the other. What comes back?",
             "show": "WITH RECURSIVE " + _TAGS + ", up AS (SELECT TagID, Label, ParentTagID, 0 AS steps FROM tags WHERE Label = 'egg timers' UNION ALL SELECT t.TagID, t.Label, t.ParentTagID, up.steps + 1 FROM tags t JOIN up ON t.TagID = up.ParentTagID) SELECT Label, steps FROM up ORDER BY steps",
             "options": ["Four rows: 'egg timers' at 0 steps, then its parent, grandparent and great-grandparent", "One row: 'egg timers' alone, since there is nothing beneath it", "Every tag in the cabinet, since each of them has a parent somewhere"],
             "answer": 0, "run": True,
             "why_not": {"B": "Alone is what the downward link, t.ParentTagID = up.TagID, would hand back. This ON looks the other way: for the parent of a row already found.", "C": "Each round adds only the parent of a row already in up, and a tag has one parent. The climb is a single line, not a flood."},
             "why": "The first SELECT finds 'egg timers'. Each round then fetches the one tag whose TagID is the last row's ParentTagID, a step higher, and stops when a parent cannot be found in the cabinet. Down or up, the recursion is the same; only the two sides of the ON change places."},
            {"id": "tree-subtree-rental", "kind": "blank",
             "do": "Everything beneath 'Kitchen gadgets' in venture_tags, at any depth: Label and depth. 'Kitchen gadgets' itself is included at depth 0, its children are depth 1, theirs depth 2. Two columns. The archivist copied the worked example out by hand and left out one word near the beginning: the word that allows tree to read itself. Type it.",
             "template": "WITH ____ " + _TAGS + ", tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Kitchen gadgets' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT Label, depth FROM tree", "fill": "RECURSIVE",
             "sql": "WITH RECURSIVE " + _TAGS + ", tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Kitchen gadgets' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT Label, depth FROM tree",
             "tip": "Without it the cabinet complains that tree refers to itself in a circle. The word goes straight after WITH and means 'this step may read its own rows': RECURSIVE."},
            {"id": "tree-depth-counts", "kind": "blank",
             "do": "How wide is each level? The recursion is on the blackboard: it starts from the tag labelled 'Food and drink' in venture_tags, at depth 0, and goes down as far as it goes. Once built, tree is a cabinet like any other, with a depth column. Two columns: the depth, and the number of tags at that depth. Shallowest first: the sort is already in place. Type what belongs between SELECT and ORDER BY.",
             "template": "WITH RECURSIVE " + _TAGS + ", tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Food and drink' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT ____ ORDER BY depth",
             "fill": "depth, COUNT(*) FROM tree GROUP BY depth",
             "sql": "WITH RECURSIVE " + _TAGS + ", tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Food and drink' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT depth, COUNT(*) FROM tree GROUP BY depth ORDER BY depth", "ordered": True,
             "tip": "Lesson 6, with tree as the cabinet: depth, COUNT(*) FROM tree GROUP BY depth.",
             "mistakes": [
                 {"fill": "depth, COUNT(*) FROM tree WHERE depth > 0 GROUP BY depth", "sql": "WITH RECURSIVE tags AS (SELECT DISTINCT TagID, Label, ParentTagID FROM venture_tags), tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Food and drink' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT depth, COUNT(*) FROM tree WHERE depth > 0 GROUP BY depth ORDER BY depth",
                  "say": "Depth 0, the starting tag itself, has been left out. It is a level too: remove the WHERE."},
                 {"fill": "depth FROM tree GROUP BY depth", "sql": "WITH RECURSIVE tags AS (SELECT DISTINCT TagID, Label, ParentTagID FROM venture_tags), tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Food and drink' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT depth FROM tree GROUP BY depth ORDER BY depth",
                  "say": "The levels are there, and nothing says how wide each one is. Add COUNT(*) after depth."},
                 {"fill": "depth, COUNT(*) FROM tags GROUP BY depth", "sql": "WITH RECURSIVE tags AS (SELECT DISTINCT TagID, Label, ParentTagID FROM venture_tags), tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Food and drink' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT depth, COUNT(*) FROM tags GROUP BY depth ORDER BY depth",
                  "say": "tags is the flat list, and it has no depth column: the depth exists only in what the recursion built. Read FROM tree."},
             ]},
            {"id": "tree-lock", "kind": "value",
             "do": "For the tray cupboard: in venture_tags, how many different tags (TagID) sit at any depth beneath the tag labelled 'Things with plugs'? Count its children, their children, and so on down; do not count the tag itself. Type the number.",
             "sql": "WITH RECURSIVE " + _TAGS + ", tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Things with plugs' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT COUNT(*) FROM tree WHERE depth > 0",
             "tip": "The recursive query from this lesson, over one row per tag, with the starting Label changed. Then SELECT COUNT(*) FROM tree WHERE depth > 0, which leaves the starting tag out.",
             "mistakes": [
                 {"sql": "WITH RECURSIVE " + _TAGS + ", tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Things with plugs' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT COUNT(*) FROM tree",
                  "say": "The tray itself was counted along with what is inside it. The archivist asked only for what sits beneath: leave depth 0 out."},
                 {"sql": "WITH " + _TAGS + " SELECT COUNT(*) FROM tags child JOIN tags parent ON parent.TagID = child.ParentTagID WHERE parent.Label = 'Things with plugs'",
                  "say": "Those are the children only, one step down. The archivist asked for the trays inside those as well, and so on to the bottom: that takes WITH RECURSIVE."},
                 {"sql": "WITH RECURSIVE " + _TAGS + ", tree AS (SELECT TagID, Label, 0 AS depth FROM tags WHERE Label = 'Things with plugs' UNION ALL SELECT t.TagID, t.Label, tree.depth + 1 FROM tags t JOIN tree ON t.ParentTagID = tree.TagID) SELECT COUNT(*) FROM venture_tags WHERE TagID IN (SELECT TagID FROM tree WHERE depth > 0)",
                  "say": "That counts records of venture_tags, where a tag is repeated on every venture that carries it. The dial wants different tags: count the rows of the tree, not of the cabinet."},
             ]},
        ],
    },
    # ------------------------------------------------------------------ 27
    {
        "title": "Checking a column against the records",
        "say": "A column's name is a claim, and a claim can be checked. To test that a column "
               "identifies each record, GROUP BY it and keep HAVING COUNT(*) > 1: nothing back "
               "means no value is used twice. To compare two lists, FULL JOIN them: it keeps the "
               "rows of both sides, with NULLs wherever one side has no partner. To test a flag or "
               "a published total, work the answer out again from the records and set the two "
               "side by side. A check that finds nothing wrong is still a result, and worth "
               "writing down.",
        "pattern": "SELECT column, COUNT(*) FROM cabinet GROUP BY column HAVING COUNT(*) > 1;\n"
                   "SELECT a.id, b.id FROM list_a a FULL JOIN list_b b ON b.id = a.id\n"
                   "WHERE a.id IS NULL OR b.id IS NULL;\n"
                   "SELECT flag, COUNT(*), COUNT(*) FILTER (WHERE id IN (SELECT id FROM facts))\n"
                   "FROM cabinet GROUP BY flag;",
        "demo": [
            {"sql": "SELECT LeadFirm, MeetingDate, COUNT(*) AS ventures FROM ventures GROUP BY LeadFirm, MeetingDate HAVING COUNT(*) > 1 ORDER BY ventures DESC, LeadFirm, MeetingDate LIMIT 5",
             "note": "A key test that fails: these pairs of LeadFirm and MeetingDate each belong to more than one venture, so the pair cannot identify a venture. Nothing is wrong with the records. The claim was simply never true."},
            {"sql": "SELECT COUNT(*) AS all_rows, COUNT(c.CountryID) AS in_countries, COUNT(rc.CountryID) AS in_loans FROM countries c FULL JOIN (SELECT DISTINCT CountryID FROM loan_countries) rc ON rc.CountryID = c.CountryID",
             "assume": ['SELECT COUNT(*) = COUNT(c.CountryID) AND COUNT(rc.CountryID) < COUNT(*) FROM countries c FULL JOIN (SELECT DISTINCT CountryID FROM loan_countries) rc ON rc.CountryID = c.CountryID'],
             "note": "A FULL JOIN of two lists of CountryID keeps every row of both. The first two numbers agree, so no loans country is missing from countries; the third is smaller, so some countries have no starter loan."},
        ],
        "quest": {
            "hook": "The lift inspector is back, with the longest form yet. It asks her to certify "
                    "that the HasTags column of the ventures cabinet says what the tag cabinet says, "
                    "and she has never certified anything without looking. Her magnifying glass is in "
                    "its case, the case has a {lock_digits}-digit lock, and the digit is the number of ventures "
                    "where the column says no and the tag cabinet says otherwise.",
            "lock": "The case of the lift inspector's magnifying glass has a {lock_digits}-digit lock.",
            "item": "a magnifying glass",
            "item_text": "It makes nothing bigger than it is. It only makes you look.",
            "outro": "The case clicks open. The inspector reads the number through the glass, writes 'checked, differences noted' on the form, and leaves the glass with you. Upstairs, set it down beside the stapler, the desk lamp, the tear-off calendar, the wall planner, the stopwatch, the letter opener, the rubber stamp, the paper chain and the nesting trays. Ten things. It is, by any inspection, a properly furnished desk.",
        },
        "drills": [
            {"id": "trust-key-predict", "assume": ['SELECT COUNT(*) = 0 FROM (SELECT Code3 FROM countries GROUP BY Code3 HAVING COUNT(*) > 1)'], "kind": "choice",
             "ask": "The inner query lists every Code3 code that appears on more than one record of the countries cabinet; the outer one counts that list. The answer is 0. What has been shown?",
             "show": "SELECT COUNT(*) FROM (SELECT Code3 FROM countries GROUP BY Code3 HAVING COUNT(*) > 1)",
             "options": ["That the query is broken", "That no Code3 code is used twice, so a code picks out one country", "That the Code3 column is empty"],
             "answer": 1, "run": True,
             "why_not": {"A": "The query ran and answered. An answer of 0 is an answer.", "C": "The 0 counts the codes that are used more than once, not the codes. The column is full; what it lacks is repeats."},
             "why": "The test looked for repeats and found none. An empty list of repeats is the result you hope for from a key test, and it is worth recording: Code3 was checked, on this date, and held."},
            {"id": "trust-key-blank", "kind": "blank",
             "do": "Could LeadFirm and MeetingDate together identify a venture? List every pair that appears on more than one record of the ventures cabinet: LeadFirm, MeetingDate, number of records. One word is missing.",
             "template": "SELECT LeadFirm, MeetingDate, COUNT(*) FROM ventures GROUP BY LeadFirm, MeetingDate ____ COUNT(*) > 1", "fill": "HAVING",
             "sql": "SELECT LeadFirm, MeetingDate, COUNT(*) FROM ventures GROUP BY LeadFirm, MeetingDate HAVING COUNT(*) > 1",
             "tip": "The word that keeps only some piles, from lesson 7."},
            {"id": "trust-flag-loans",
             "do": "loans has a HasTags column, true or false, and the loan_topics cabinet holds tags per LoanID. Put the flag beside the facts. Per value of HasTags: the flag, the number of loans, and the number of those loans that own at least one record in loan_topics. Three columns.",
             "sql": "SELECT HasTags, COUNT(*), COUNT(*) FILTER (WHERE LoanID IN (SELECT LoanID FROM loan_topics)) FROM loans GROUP BY HasTags",
             "tip": "No join: count from loans alone. The third column is COUNT(*) FILTER (WHERE LoanID IN (SELECT LoanID FROM loan_topics)), and GROUP BY HasTags.",
             "mistakes": [
                 {"sql": "SELECT r.HasTags, COUNT(*), COUNT(t.LoanID) FROM loans r LEFT JOIN loan_topics t ON t.LoanID = r.LoanID GROUP BY r.HasTags",
                  "say": "After the join a loan appears once per tag, so both counts are inflated. Count from loans alone, and ask about the tags inside the FILTER with IN ( ... )."},
                 {"sql": "SELECT r.HasTags, COUNT(*), COUNT(t.LoanID) FROM loans r JOIN loan_topics t ON t.LoanID = r.LoanID GROUP BY r.HasTags",
                  "say": "The plain JOIN dropped every loan with no tag before anything was counted, and each loan that is left appears once per tag, so both numbers count tags. Count from loans alone, and ask about the tags inside the FILTER with IN ( ... )."},
                 {"sql": "SELECT HasTags, COUNT(*) FROM loans GROUP BY HasTags",
                  "say": "That is what the flag claims. Add the third column, the facts: how many loans of each pile own records in loan_topics."},
                 {"sql": "SELECT HasTags, COUNT(*), COUNT(*) FILTER (WHERE LoanID IN (SELECT LoanID FROM loan_tags)) FROM loans GROUP BY HasTags",
                  "say": "That checks the flag against loan_tags, the other tag cabinet. The request names loan_topics."},
             ]},
            {"id": "trust-verdict-predict", "facts": {'miss, filed, real': 'SELECT COUNT(*) FILTER (WHERE MonthsGiven IS NULL OR MonthsAsked IS NULL), COUNT(*) FILTER (WHERE NOT COALESCE(MonthsGiven >= MonthsAsked, FALSE)), COUNT(*) FILTER (WHERE MonthsGiven < MonthsAsked) FROM loans'}, "assume": ['SELECT COUNT(*) >= 2 FROM loans WHERE MonthsGiven IS NULL OR MonthsAsked IS NULL'], "kind": "choice",
             "ask": "loans has MonthsAsked and MonthsGiven, two numbers, and on {miss} loans at least one of the two is missing. The lift inspector's first draft sorts every loan into same, longer or shorter. Where do those {miss} loans land?",
             "show": "SELECT CASE WHEN MonthsGiven = MonthsAsked THEN 'same' WHEN MonthsGiven > MonthsAsked THEN 'longer' ELSE 'shorter' END AS verdict, COUNT(*) FROM loans GROUP BY verdict",
             "options": ["Under shorter, beside the loans that really were shortened", "Nowhere: a loan with a missing number drops out of the count", "Under same, because a missing value equals a missing value"],
             "answer": 0, "run": True,
             "why_not": {"B": "COUNT(*) counts every record, and the CASE hands every record some verdict. Nothing drops out; the question is which pile it joins.", "C": "NULL = NULL is not true. It is unknown, and a WHEN lets through only what is true."},
             "why": "A comparison with a missing value is never true, so both WHENs fail and the loan falls through to the ELSE. The draft files {filed} loans under shorter where {real} belong. The remedy is a WHEN for each comparison that can be true and an honest ELSE for the rest: WHEN MonthsGiven < MonthsAsked THEN 'shorter' ELSE 'unknown' END."},
            {"id": "trust-full-join-blank", "kind": "blank",
             "do": "venture_tags and loan_topics both file their tags by TagID. Do they use the same tags? Compare the two lists of different TagIDs. One row, three numbers: TagIDs found only in venture_tags, TagIDs found only in loan_topics, TagIDs found in both. The join must keep the unmatched rows of both sides. One word is missing.",
             "template": "SELECT COUNT(*) FILTER (WHERE f.TagID IS NULL), COUNT(*) FILTER (WHERE p.TagID IS NULL), COUNT(*) FILTER (WHERE p.TagID = f.TagID) FROM (SELECT DISTINCT TagID FROM venture_tags) p ____ JOIN (SELECT DISTINCT TagID FROM loan_topics) f ON f.TagID = p.TagID", "fill": "FULL",
             "sql": "SELECT COUNT(*) FILTER (WHERE f.TagID IS NULL), COUNT(*) FILTER (WHERE p.TagID IS NULL), COUNT(*) FILTER (WHERE p.TagID = f.TagID) FROM (SELECT DISTINCT TagID FROM venture_tags) p FULL JOIN (SELECT DISTINCT TagID FROM loan_topics) f ON f.TagID = p.TagID",
             "tip": "LEFT would keep the unmatched rows of one side only, and the second number would be 0. The word that keeps both sides: FULL."},
            {"id": "trust-orphan-ids",
             "do": "loans names each loan's delivery partner by FirmID, and it is tempting to join that to firms. Not every delivery partner is a registered firm, so first see what such a join would quietly drop. One row, two numbers: how many starter loans carry a FirmID that has no record in the firms cabinet, then how many different FirmIDs those are. Loans with no FirmID at all are a separate matter: leave them out.",
             "sql": "SELECT COUNT(*), COUNT(DISTINCT FirmID) FROM loans r WHERE FirmID IS NOT NULL AND NOT EXISTS (SELECT 1 FROM firms e WHERE e.FirmID = r.FirmID)",
             "tip": "Lesson 13: WHERE FirmID IS NOT NULL AND NOT EXISTS (SELECT 1 FROM firms e WHERE e.FirmID = r.FirmID). Then COUNT(*) and COUNT(DISTINCT FirmID).",
             "mistakes": [
                 {"sql": "SELECT COUNT(*), COUNT(DISTINCT FirmID) FROM loans r WHERE NOT EXISTS (SELECT 1 FROM firms e WHERE e.FirmID = r.FirmID)",
                  "say": "The first number includes the loans with no FirmID at all. A missing ID is not the same finding as an ID that leads nowhere: add FirmID IS NOT NULL."},
                 {"sql": "SELECT COUNT(*), COUNT(DISTINCT FirmID) FROM loans r WHERE EXISTS (SELECT 1 FROM firms e WHERE e.FirmID = r.FirmID)",
                  "say": "Those are the loans whose FirmID does have a record in firms. The request is for the others: NOT EXISTS."},
                 {"sql": "SELECT COUNT(DISTINCT FirmID) FROM loans r WHERE FirmID IS NOT NULL AND NOT EXISTS (SELECT 1 FROM firms e WHERE e.FirmID = r.FirmID)",
                  "say": "That is the number of different FirmIDs. Put the number of loans in front of it: COUNT(*)."},
             ]},
            {"id": "trust-published-recount", "facts": {'k': 'SELECT COUNT(*) FROM countries c WHERE NOT EXISTS (SELECT 1 FROM loan_countries rc WHERE rc.CountryID = c.CountryID)'}, "assume": ['SELECT COUNT(*) >= 2 FROM countries c WHERE NOT EXISTS (SELECT 1 FROM loan_countries rc WHERE rc.CountryID = c.CountryID)'], "kind": "blank",
             "do": "countries publishes a StarterLoans column: a number of starter loans per country. loan_countries has one record per loan and country, so the number can be counted again. One row, three numbers: the number of countries, how many of them have a StarterLoans equal to the recount, and how many have a StarterLoans that differs from it. A country with no record in loan_countries has nothing to join to, so its recount arrives as NULL and must be read as 0. The recount step, the LEFT JOIN and the third number are on the blackboard. Type the second number, in the shape of the third.",
             "template": "WITH recount AS (SELECT CountryID, COUNT(*) AS n FROM loan_countries GROUP BY CountryID) SELECT COUNT(*), ____, COUNT(*) FILTER (WHERE c.StarterLoans <> COALESCE(k.n, 0)) FROM countries c LEFT JOIN recount k ON k.CountryID = c.CountryID",
             "fill": "COUNT(*) FILTER (WHERE c.StarterLoans = COALESCE(k.n, 0))",
             "sql": "WITH recount AS (SELECT CountryID, COUNT(*) AS n FROM loan_countries GROUP BY CountryID) SELECT COUNT(*), COUNT(*) FILTER (WHERE c.StarterLoans = COALESCE(k.n, 0)), COUNT(*) FILTER (WHERE c.StarterLoans <> COALESCE(k.n, 0)) FROM countries c LEFT JOIN recount k ON k.CountryID = c.CountryID",
             "tip": "The third number with the sign changed: COUNT(*) FILTER (WHERE c.StarterLoans = COALESCE(k.n, 0)). The COALESCE turns the NULL recount of a country with no records into a 0.",
             "mistakes": [
                 {"fill": "COUNT(*) FILTER (WHERE c.StarterLoans = k.n)", "sql": "WITH recount AS (SELECT CountryID, COUNT(*) AS n FROM loan_countries GROUP BY CountryID) SELECT COUNT(*), COUNT(*) FILTER (WHERE c.StarterLoans = k.n), COUNT(*) FILTER (WHERE c.StarterLoans <> COALESCE(k.n, 0)) FROM countries c LEFT JOIN recount k ON k.CountryID = c.CountryID",
                  "say": "{k:Word} countries would be in neither the second number nor the third. They have no record to join to, so their recount is NULL, and NULL is neither equal nor different. COALESCE(k.n, 0) makes it a 0."},
                 {"fill": "COUNT(*) FILTER (WHERE c.StarterLoans <> COALESCE(k.n, 0))", "sql": "WITH recount AS (SELECT CountryID, COUNT(*) AS n FROM loan_countries GROUP BY CountryID) SELECT COUNT(*), COUNT(*) FILTER (WHERE c.StarterLoans <> COALESCE(k.n, 0)), COUNT(*) FILTER (WHERE c.StarterLoans <> COALESCE(k.n, 0)) FROM countries c LEFT JOIN recount k ON k.CountryID = c.CountryID",
                  "say": "That is the third number again. The second counts the countries where the two agree: an equals sign."},
                 {"fill": "COUNT(*) FILTER (WHERE c.Approved = COALESCE(k.n, 0))", "sql": "WITH recount AS (SELECT CountryID, COUNT(*) AS n FROM loan_countries GROUP BY CountryID) SELECT COUNT(*), COUNT(*) FILTER (WHERE c.Approved = COALESCE(k.n, 0)), COUNT(*) FILTER (WHERE c.StarterLoans <> COALESCE(k.n, 0)) FROM countries c LEFT JOIN recount k ON k.CountryID = c.CountryID",
                  "say": "That sets the Approved column against the recount, and Approved is about ventures. The column under test is StarterLoans."},
             ]},
            {"id": "trust-lock", "kind": "value",
             "do": "For the inspector's form: ventures has a HasTags column, true or false, and venture_tags holds the tags per VentureID. How many ventures have HasTags false and yet own at least one record in venture_tags? A true/false column can stand as a test by itself: WHERE HasTags keeps the true ones, WHERE NOT HasTags the false ones. Type the number.",
             "sql": "SELECT COUNT(*) FROM ventures WHERE NOT HasTags AND VentureID IN (SELECT VentureID FROM venture_tags)",
             "tip": "The loans check again, on the other cabinets: SELECT HasTags, COUNT(*), COUNT(*) FILTER (WHERE VentureID IN (SELECT VentureID FROM venture_tags)) FROM ventures GROUP BY HasTags. Read the third number on the false row.",
             "mistakes": [
                 {"sql": "SELECT COUNT(*) FROM ventures WHERE NOT HasTags",
                  "say": "That is every venture whose flag says no. The form asks how many of those own a record in venture_tags all the same."},
                 {"sql": "SELECT COUNT(*) FROM ventures WHERE NOT HasTags AND VentureID NOT IN (SELECT VentureID FROM venture_tags)",
                  "say": "Those are the ventures where the flag is right: it says no tags, and none are found. The inspector wants the ones where the tag cabinet says otherwise."},
                 {"sql": "SELECT COUNT(*) FROM ventures WHERE HasTags AND VentureID NOT IN (SELECT VentureID FROM venture_tags)",
                  "say": "That is the opposite disagreement: flag says yes, tag cabinet says no. The lock is set to the ventures whose flag says no."},
             ]},
        ],
    },
]
