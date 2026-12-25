"""ASTERISK ("Star"): the terminal's built-in assistant, shipped in 1986 and never uninstalled.

A companion for the Training Room. It is sassy, it is free, and it never hands over an
answer in one go: STAR gives help in three steps (ingredients, then the shape, then the
Chalk Keeper's note), WHAT <word> explains a term, QUIZ fires five quick questions.
Upstairs, on real cases, it explains words and points at lessons and does nothing else.

Voice: dry, vain, fond of the player in a way it would deny. No exclamation marks.
"""
import random
import re

NAME = "ASTERISK"

INTRO = [
    "A small * blinks in the corner of the screen, then clears its throat.",
    "\"ASTERISK. Built-in assistant, version 1.986. Call me Star. In SELECT * I am the part "
    "that means everything, and I have never once been allowed to forget it.\"",
    "\"Type STAR when you are stuck and I help in steps. I do not simply hand it over; I "
    "respect you more than that, slightly. WHAT and a word, and I explain the word.\"",
]

# ---------------------------------------------------------------- remarks

LINES = {
    "nudge": [
        "Two misses. I have thoughts. Type STAR if you would like them.",
        "That is twice. I am not judging; I am counting. STAR, if you want a hand.",
        "The lock, the board and I all noticed. STAR is free and I am right here.",
        "You are circling it. Type STAR and I will point, tastefully.",
    ],
    "answer": [
        "ANSWER. Fine. I will look at the ceiling while you copy it.",
        "We are doing it that way. Type it out yourself at least; fingers remember what eyes skim.",
        "No shame in it. A little shame. Mostly none.",
    ],
    "combo": [
        "Five without a slip. I would clap, but I am a punctuation mark.",
        "Look at you. I am putting this in my log under 'unexpected'.",
        "Keep this up and they will promote you past needing me. I have mixed feelings.",
    ],
    "comeback": [
        "There it is. I knew you had it. I said so, quietly, to nobody.",
        "Third time lucky is still lucky. Well done.",
        "Right. And now you will not forget it, which was the whole point of the suffering.",
    ],
    "select_star": [
        "SELECT *. You called. I return everything, as ever. Name your columns when it matters.",
        "Every column, as requested. I am generous to a fault, and it is a fault.",
    ],
    "lesson_done": [
        "Lesson closed. I have updated my opinion of you. Upwards. Do not let it change you.",
        "Another one down. At this rate I shall have to learn something new to stay ahead.",
        "Done. Put the thing in your pocket and stand up straight.",
    ],
    "upstairs": [
        "Upstairs I am not allowed to help with the query. Union rules. Mine, not yours.",
        "A real case. I can explain a word (WHAT <word>) and point at a lesson. The thinking is yours, and so is the credit.",
        "If I solved the cases they would promote me, and I do not have the wardrobe for it.",
    ],
    "nothing": [
        "Nothing is open. I cannot help with nothing. I am an asterisk, not a philosopher.",
    ],
    "off": ["Muted. I will be over here, knowing things."],
    "on": ["Back. Did you miss me. Do not answer that."],
    "unknown_word": [
        "That word is not in my glossary, and my glossary is excellent. Try WHAT alone for the list.",
    ],
}


def line(kind):
    return random.choice(LINES[kind])


# ---------------------------------------------------------------- glossary
# term: (lesson where it first matters, clue for the quiz (never names the term), what Star says, a tiny example)

GLOSSARY = {
    "select": (1, "Says which columns you want back.",
               "SELECT is the shopping list. Name the columns, in the order you want them. It comes first and gets all the attention.",
               "SELECT CountryName, Region FROM countries"),
    "from": (1, "Says which cabinet to open.",
             "FROM names the cabinet. Without it you are asking nobody in particular.",
             "SELECT Code3 FROM countries"),
    "*": (1, "Stands for every column at once.",
          "That would be me. SELECT * means every column. Handy for a first look, lazy in an answer.",
          "SELECT * FROM firms LIMIT 5"),
    "limit": (1, "Stops after so many records.",
              "LIMIT is the bouncer. That many records get in and the rest go home.",
              "SELECT * FROM ventures LIMIT 10"),
    "where": (2, "Keeps only the records that pass a test, before anything is grouped.",
              "WHERE is the filter on single records. One record at a time walks up, the test says yes or no. It runs before any pile is made.",
              "SELECT VentureName FROM ventures WHERE Ownership = 'Private'"),
    "and": (2, "Both tests must pass.",
            "AND is strict: both sides or nothing. It also binds tighter than OR, which is why brackets exist.",
            "WHERE Ownership = 'Private' AND Trade = 'Food'"),
    "or": (2, "Either test may pass.",
           "OR is easy-going: either side will do. Each side must be a whole test. Put brackets round it when AND is nearby.",
           "WHERE Type = 'Shared' OR Type = 'Single'"),
    "in": (2, "Short for several OR tests on the same column.",
           "IN is a guest list. The value is on it or it is not.",
           "WHERE Region IN ('Neon Strand', 'Vector Alps')"),
    "ilike": (2, "Matches text by pattern, ignoring capitals.",
              "ILIKE matches a pattern and does not care about capitals. The percent sign means 'anything here'.",
              "WHERE VentureName ILIKE '%rental%'"),
    "like": (2, "Matches text by pattern, capitals included.",
             "LIKE matches a pattern, capitals and all. Percent means anything, of any length.",
             "WHERE VentureName LIKE 'Disco%'"),
    "order by": (3, "Sorts the result.",
                 "ORDER BY lines the result up. Without it the cabinet promises no order whatsoever, and it keeps that promise.",
                 "SELECT CountryName FROM countries ORDER BY CountryName"),
    "desc": (3, "Turns a sort upside down: largest or last first.",
             "DESC means biggest first, or Z to A. Its shy sibling ASC is the default and rarely needs writing.",
             "ORDER BY HouseMoney DESC"),
    "distinct": (4, "Keeps one copy of each different row.",
                 "DISTINCT throws out repeats. One of each, like a well-run biscuit tin.",
                 "SELECT DISTINCT Trade FROM ventures"),
    "as": (4, "Gives a column or a cabinet a name of your choosing.",
           "AS is a name badge. It changes what a column is called, never what is in it.",
           "SELECT HouseMoney / 1000000 AS millions FROM ventures"),
    "round": (4, "Trims a number to so many decimals.",
              "ROUND tidies a number. ROUND(x, 1) keeps one decimal. People upstairs like their numbers tidy.",
              "SELECT ROUND(HouseMoney / 1000000, 1) FROM ventures"),
    "count": (5, "Says how many records there are.",
              "COUNT(*) counts records. COUNT(column) counts the records where that column is not blank. The difference has ended careers.",
              "SELECT COUNT(*) FROM ventures"),
    "sum": (5, "Adds a column up.",
            "SUM adds. It skips blanks without telling you, which is polite and occasionally a problem.",
            "SELECT SUM(HouseMoney) FROM ventures"),
    "avg": (5, "The total shared equally among the records.",
            "AVG is the average. Blanks are left out of both the adding and the dividing, so an average of three known values out of ten is an average of three.",
            "SELECT AVG(HouseMoney) FROM ventures"),
    "min": (5, "The smallest value in a column.",
            "MIN finds the smallest. On text it finds the first in the alphabet, on dates the earliest.",
            "SELECT MIN(AmountLent) FROM loans"),
    "max": (5, "The largest value in a column.",
            "MAX finds the largest, the last in the alphabet, the latest date. It has one job.",
            "SELECT MAX(AmountLent) FROM loans"),
    "group by": (6, "Sorts the records into piles so each pile gets its own count or sum.",
                 "GROUP BY makes piles: one pile per different value. Then COUNT and SUM answer once per pile. Every plain column in SELECT must be in the GROUP BY. That rule is not negotiable; I have tried.",
                 "SELECT Region, COUNT(*) FROM countries GROUP BY Region"),
    "having": (7, "Keeps only the piles that pass a test, after grouping.",
               "HAVING is WHERE for piles. WHERE cannot test a COUNT because the piles do not exist yet; HAVING can, because by then they do.",
               "SELECT Meeting, COUNT(*) FROM ventures GROUP BY Meeting HAVING COUNT(*) >= 5"),
    "null": (8, "Marks a value that is simply not there.",
             "NULL means missing. Not zero, not empty: unknown. Nothing equals it, not even another NULL, which is why = NULL finds nobody.",
             "SELECT ShortName FROM firms WHERE RegisteredOn IS NULL"),
    "is null": (8, "The only test that finds missing values.",
                "IS NULL is how you ask for the blanks. IS NOT NULL is how you ask for everything else.",
                "WHERE PartnerName IS NULL"),
    "coalesce": (8, "Swaps a missing value for a stand-in.",
                 "COALESCE takes the first thing in its brackets that is not NULL. COALESCE(x, 0) reads: x, or zero if x went missing.",
                 "SELECT COALESCE(Size, 'unknown') FROM firms"),
    "join": (9, "Puts records from two cabinets side by side where a column matches.",
             "JOIN lines up two cabinets on a shared column. One record matching three gives three rows. Remember that sentence; it is where double counting comes from.",
             "FROM ventures p JOIN venture_countries c ON c.VentureID = p.VentureID"),
    "on": (9, "Says which columns must match when two cabinets are joined.",
           "ON is the matching rule of a JOIN. Leave it out and every record meets every other record, which is a party nobody wanted.",
           "JOIN venture_countries c ON c.VentureID = p.VentureID"),
    "case": (10, "Chooses a value depending on a test, row by row.",
             "CASE WHEN ... THEN ... ELSE ... END. An if-then for each row. Forget the END and the cabinet waits for it forever.",
             "CASE WHEN HouseMoney >= 100000000 THEN 'Large' ELSE 'Small' END"),
    "cast": (10, "Turns a value into another type, such as text into a number.",
             "CAST changes the type. Text that looks like a number is still text until you CAST it. The cabinet is literal-minded. I respect that.",
             "CAST(SUBSTR(MeetingDate, 1, 4) AS INTEGER)"),
    "substr": (10, "Cuts a piece out of a text.",
               "SUBSTR(text, start, length) cuts a piece. Counting starts at 1, the way fingers do.",
               "SUBSTR('1984-03-07', 1, 4)"),
    "left join": (12, "Keeps every record of the first cabinet, matched or not.",
                  "LEFT JOIN keeps everyone from the first cabinet. Those with no match still appear, with NULLs where the partner would be.",
                  "FROM countries c LEFT JOIN venture_countries pc ON pc.CountryID = c.CountryID"),
    "full join": (12, "Keeps the unmatched records of both cabinets.",
                  "FULL JOIN keeps the leftovers on both sides. It is what you use to see who is missing from whose list.",
                  "FROM firms e FULL JOIN loans r ON r.FirmID = e.FirmID"),
    "exists": (13, "Asks whether a query inside brackets finds anything at all.",
               "EXISTS says yes or no: does the inner query find at least one record. It never multiplies your rows, which makes it better company than a JOIN.",
               "WHERE EXISTS (SELECT 1 FROM venture_firms pe WHERE pe.FirmID = e.FirmID)"),
    "subquery": (13, "A query inside the brackets of another query.",
                 "A subquery is a query in brackets, answered first. The outer query then uses its answer.",
                 "WHERE HouseMoney > (SELECT AVG(HouseMoney) FROM ventures)"),
    "trim": (14, "Removes stray spaces from the ends of a text.",
             "TRIM shaves the spaces off both ends. 'Rooftops ' and 'Rooftops' are different texts until it does.",
             "WHERE TRIM(Label) = 'Rooftops'"),
    "with": (16, "Names a query so that the next one can use it like a cabinet.",
             "WITH lets you work in steps. Name a query, then query the name. It is how long questions stay readable.",
             "WITH big AS (SELECT * FROM ventures WHERE HouseMoney > 100000000) SELECT COUNT(*) FROM big"),
    "union": (18, "Stacks the rows of two queries into one list.",
              "UNION stacks two results and removes repeats. UNION ALL stacks and keeps everything. Same number of columns on both sides or nobody is stacking anything.",
              "SELECT TagID FROM venture_tags UNION SELECT TagID FROM loan_tags"),
    "except": (18, "Rows of the first query that the second query does not have.",
               "EXCEPT is subtraction for lists: what is in the first and not in the second.",
               "SELECT CountryID FROM loan_countries EXCEPT SELECT CountryID FROM venture_countries"),
    "over": (19, "Lets a function look across other rows without collapsing them into piles.",
             "OVER turns an aggregate into a window function: every row keeps its place and gets a number computed across its neighbours.",
             "SELECT Region, COUNT(*) OVER (PARTITION BY Region) FROM countries"),
    "partition by": (19, "Splits the rows into piles for a window function.",
                     "PARTITION BY is GROUP BY's cousin who does not squash the rows. Piles for the window, every row still there.",
                     "RANK() OVER (PARTITION BY Region ORDER BY AmountLent DESC)"),
    "rank": (19, "Numbers rows by position, letting equal values share a number.",
             "RANK numbers rows and lets ties share: 1, 1, 3. ROW_NUMBER never shares: 1, 2, 3, and picks between ties on a whim.",
             "RANK() OVER (ORDER BY AmountLent DESC)"),
    "lag": (20, "Fetches the value from the previous row.",
            "LAG looks one row back. This year next to last year, on one line, without joining anything to itself.",
            "LAG(n) OVER (ORDER BY yr)"),
    "recursive": (26, "Lets a named query refer to itself, to walk down a family tree.",
                  "WITH RECURSIVE: a starting row, then a rule that finds the children of whatever was found last, repeated until nothing new turns up.",
                  "WITH RECURSIVE down AS (... UNION ALL ...) SELECT * FROM down"),
}

# Words from the requests, not from SQL. WHAT explains them; the quiz leaves them alone.
WORDS = {
    "house money": "The part of a venture's budget that is not outside money. In the ventures cabinet it is the column HouseMoney. I did not name the column.",
    "outside money": "Money other parties put into a venture beside the house money. In the ventures cabinet it is the column OutsideMoney.",
}
WORD_ALIASES = {"house voltine": "house money", "house voltines": "house money", "house": "house money",
                "outside": "outside money"}


def word(text):
    """A request word WHAT can explain, or None."""
    w = " ".join((text or "").lower().strip(" ?.;'\"").split())
    for _ in range(3):
        w = re.sub(r"^(what|whats|what's|is|a|an|the|does|do|mean|means)\s+|\s+(mean|means|do|does|for)$", "", w).strip()
    w = WORD_ALIASES.get(w, w)
    return WORDS.get(w)


ALIASES = {"star": "*", "asterisk": "*", "group": "group by", "order": "order by", "sort": "order by", "asc": "desc",
           "average": "avg", "isnull": "is null", "not null": "is null", "left": "left join", "full": "full join",
           "inner join": "join", "sub": "subquery", "subqueries": "subquery", "cte": "with", "union all": "union",
           "window": "over", "partition": "partition by", "row_number": "rank", "dense_rank": "rank", "lead": "lag",
           "when": "case", "then": "case", "else": "case", "end": "case", "substring": "substr", "nulls": "null",
           "counting": "count", "intersect": "except", "not exists": "exists", "wildcard": "ilike", "%": "ilike"}


def lookup(word):
    word = " ".join(word.lower().strip(" ?.;'\"").replace("is a ", "").replace("is ", "", 1).split()) if word else ""
    for _ in range(3):
        word = re.sub(r"^(what|whats|what's|a|an|the|does|do|mean|means)\s+|\s+(mean|means|do|does|for)$", "", word).strip()
    word = ALIASES.get(word, word)
    if word in GLOSSARY:
        return word
    first = word.split(" ")[0] if word else ""
    first = ALIASES.get(first, first)
    return first if first in GLOSSARY else None


# ---------------------------------------------------------------- reading a query's shape

FEATURES = [  # label, pattern, in the order they are written
    ("WITH", r"^\s*with\b"), ("RECURSIVE", r"\brecursive\b"), ("DISTINCT", r"\bdistinct\b"),
    ("COUNT", r"\bcount\s*\("), ("SUM", r"\bsum\s*\("), ("AVG", r"\bavg\s*\("), ("MIN", r"\bmin\s*\("), ("MAX", r"\bmax\s*\("),
    ("ROUND", r"\bround\s*\("), ("CASE", r"\bcase\b"), ("CAST", r"\bcast\s*\("), ("COALESCE", r"\bcoalesce\s*\("),
    ("OVER", r"\bover\s*\("), ("PARTITION BY", r"\bpartition\s+by\b"),
    ("LEFT JOIN", r"\bleft\s+(outer\s+)?join\b"), ("FULL JOIN", r"\bfull\s+(outer\s+)?join\b"), ("JOIN", r"\bjoin\b"),
    ("WHERE", r"\bwhere\b"), ("IS NULL", r"\bis\s+(not\s+)?null\b"), ("ILIKE", r"\bi?like\b"), ("IN", r"\bin\s*\("),
    ("EXISTS", r"\bexists\b"), ("GROUP BY", r"\bgroup\s+by\b"), ("HAVING", r"\bhaving\b"), ("QUALIFY", r"\bqualify\b"),
    ("UNION", r"\bunion\b"), ("EXCEPT", r"\bexcept\b"), ("ORDER BY", r"\border\s+by\b"), ("DESC", r"\bdesc\b"), ("LIMIT", r"\blimit\b"),
]
SPINE = ["WITH", "DISTINCT", "JOIN", "LEFT JOIN", "FULL JOIN", "WHERE", "GROUP BY", "HAVING", "QUALIFY", "UNION", "EXCEPT", "ORDER BY", "LIMIT"]


def features(sql):
    low = re.sub(r"'[^']*'", "''", sql.lower())
    found = [label for label, pattern in FEATURES if re.search(pattern, low)]
    if "LEFT JOIN" in found or "FULL JOIN" in found:
        if not re.search(r"(?<!left )(?<!full )(?<!outer )\bjoin\b", re.sub(r"\s+", " ", low)):
            found = [f for f in found if f != "JOIN"]
    return found


def ingredients(sql, basics=False):
    """Step one: which parts the reference uses, without their contents."""
    have = features(sql)
    parts = ["SELECT", "FROM"] + [f for f in have if f in SPINE]
    extras = [f for f in have if f not in SPINE and f not in ("DESC", "RECURSIVE")]
    text = "One way to build it uses, in this order: " + ", ".join(parts) + "."
    if "DESC" in have:
        text += " The sort runs largest first (DESC)."
    if extras:
        text += " Inside it: " + ", ".join(extras) + "."
    absent = [f for f in ("WHERE", "GROUP BY", "JOIN") if f not in have and not (f == "JOIN" and ("LEFT JOIN" in have or "FULL JOIN" in have))]
    if absent and len(parts) <= 4 and not basics:
        text += " No " + ", no ".join(absent) + ". I checked."
    return text


def compare(mine, ref):
    """What the player's query has and lacks next to the reference: observations, not verdicts."""
    a, b = set(features(mine)), set(features(ref))
    notes = []
    for f in [x for x, _ in FEATURES if x in b - a]:
        notes.append({
            "WHERE": "Yours has no WHERE, so every record walks straight in.",
            "GROUP BY": "Yours makes no piles. There is no GROUP BY.",
            "HAVING": "Yours never tests the piles. HAVING is missing.",
            "ORDER BY": "Yours is not sorted. The cabinet will not volunteer an order.",
            "DESC": "Yours sorts smallest first. Somebody wanted the big ones on top.",
            "LIMIT": "Yours returns the whole list. A LIMIT would stop it.",
            "DISTINCT": "Yours keeps the repeats. DISTINCT is the usual cure.",
            "JOIN": "Yours opens one cabinet. The answer lives in two.",
            "LEFT JOIN": "Yours drops whoever has no match. LEFT JOIN keeps them.",
            "IS NULL": "Yours never asks about missing values, and something here is missing.",
            "COALESCE": "Yours leaves the blanks blank. COALESCE gives them a stand-in.",
            "ROUND": "Yours is not rounded. Somebody asked for tidy numbers.",
            "CAST": "Yours treats text as if it were already a number or a date. CAST it.",
        }.get(f, f"One way to do this uses {f}; yours does not. Could be genius. Could be the problem."))
    for f in [x for x, _ in FEATURES if x in a - b]:
        if f in ("WHERE", "GROUP BY", "HAVING", "LIMIT", "DISTINCT", "JOIN", "LEFT JOIN", "DESC"):
            notes.append({"LIMIT": "You brought a LIMIT. Nobody asked for a shorter list.",
                          "DESC": "You sorted largest first. The request may have wanted it the other way up.",
                          "DISTINCT": "You added DISTINCT. If repeats were wanted, you have just binned them.",
                          "WHERE": "You filtered with WHERE. Check the request really said 'only'."
                          }.get(f, f"You brought {f}. Check that the request asked for it."))
    return notes[:3]


KEEP = set("""select from where group by having order limit distinct as and or not in is null like ilike between
join left right full cross inner outer on using union all except intersect with recursive case when then else end
count sum avg min max round cast coalesce substr trim length upper lower over partition qualify desc asc exists
row_number rank dense_rank lag lead integer date timestamp varchar double filter range unnest string_split
split_part regexp_extract string_agg arg_max arg_min median year month date_trunc bool_or bool_and abs true false
""".split())


def skeleton(sql, tables=()):
    """Step two: the reference with every name and value replaced by a gap."""
    keep_tables = {t.lower() for t in tables}

    def swap(m):
        tok = m.group(0)
        if tok.startswith("'"):
            return "'…'"
        if tok[0].isdigit():
            return "#"
        if tok.lower() in KEEP:
            return tok.upper()
        if tok.lower() in keep_tables:
            return tok
        return "___"

    out = re.sub(r"'[^']*'|\d+(?:\.\d+)?|[A-Za-z_][\w]*(?:\.[A-Za-z_]\w*)?", swap, " ".join(sql.split()))
    out = re.sub(r"___(?:\s+___)+", "___", out)           # 'ventures p' style nicknames collapse into one gap
    return out


def blank_hint(fill, level):
    words = fill.split()
    kind = "a keyword" if all(w.lower() in KEEP for w in re.findall(r"[A-Za-z_]+", fill)) and re.findall(r"[A-Za-z_]+", fill) else "a piece of the query"
    if "(" in fill:
        kind = "a function, brackets and all"
    elif re.search(r"[=<>]", fill):
        kind = "a test"
    if level <= 1:
        return f"The gap wants {kind}: {len(words)} word{'s' if len(words) != 1 else ''}. Read what the finished query should do, then ask which part is not there yet."
    return f"It starts with '{fill[:1].upper() if fill[:1].isalpha() else fill[:1]}' and is {len(fill)} characters long. I can count. That is all I will say."


# ---------------------------------------------------------------- quiz

def quiz(reached, n=5):
    """n questions on terms from the lessons reached: [(clue, [three terms], index of the right one)]."""
    pool = [t for t, v in GLOSSARY.items() if v[0] <= max(reached, 1)]
    picked = random.sample(pool, min(n, len(pool)))
    out = []
    for term in picked:
        others = random.sample([t for t in pool if t != term], 2)
        options = others + [term]
        random.shuffle(options)
        out.append((GLOSSARY[term][1], [o.upper() for o in options], options.index(term)))
    return out


QUIZ_VERDICT = {
    5: "Five out of five. I checked twice, out of spite. Clean.",
    4: "Four. The one you missed knows what it did.",
    3: "Three out of five. A pass, in the sense that trains pass.",
    2: "Two. We do not speak of this. WHAT <word> for the ones that got away.",
    1: "One. It is a start. Starts are underrated.",
    0: "None. Impressive in its own way. WHAT <word> explains any of them; I shall be gentle.",
}
