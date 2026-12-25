"""World content for SELECT * FROM BASEMENT: rooms, objects, residents, and small talk. Pure data."""

PLACES = {
    "basement": {
        "art": (
            " ┌────────────────────────────────────────────┐\n"
            " │  SELECT    what you want                   │\n"
            " │  FROM      the cabinet it lives in         │\n"
            " │  WHERE     which records           ░░░     │\n"
            " │  ORDER BY  how to line them up    ░░░░░    │\n"
            " │  ;                                 ░░░     │\n"
            " └────────────────────────────────────────────┘\n"
            "   ═══════════════════════════════   [■] [■] ·"
        ),
        "look_extra": [
            "The chalk dust in the air has settled a little lower than last time.",
            "Somebody has wiped the blackboard, though not very well, and yesterday shows through.",
            "The radiator ticks twice, considers a third, and decides against it.",
            "Footsteps cross the ceiling from south to north and stop above the lift.",
        ],
        "ambient": [
            "A pipe overhead knocks three times. Nobody answers it.",
            "Chalk squeaks on the blackboard. It is a small sound and it goes right through you.",
            "The boiler next door clears its throat and settles again.",
            "A floppy disk slides under the door, freshly ironed.",
            "Somewhere above, the pneumatic tube rattles past. Its business is not down here.",
            "The Chalk Keeper bangs two dusters together. A grey cloud drifts towards the stairs.",
            "A drop of water lands in a bucket you had not noticed. The bucket is nearly full.",
            "The single bulb dims, brightens, and carries on as if nothing had happened.",
            "The practice cabinets settle on their feet with a soft metallic sigh.",
            "A stick of chalk snaps. The Chalk Keeper pockets both halves without comment.",
            "From the stairwell comes the smell of toast from some higher and luckier floor.",
            "The radiator gurgles. It has been warming up to something since the winter of 1979.",
            "Someone long ago scratched a lone semicolon into the desk. You find it with your thumb.",
        ],
        "things": {
            "terminal": {
                "aka": ["screen", "computer", "keyboard", "monitor"],
                "text": "An older model than the one upstairs, with a deeper green and a slower "
                        "cursor. The keys have been worn smooth by beginners, the semicolon most of "
                        "all. A strip of tape on the casing reads: PRACTICE. NOTHING HERE IS REAL "
                        "EXCEPT THE HABITS.",
            },
            "stairs": {
                "aka": ["staircase", "steps", "stairwell"],
                "text": "Fourteen concrete steps with a handrail painted the green of your terminal. "
                        "They go up to the Registry and nowhere else. UP takes them.",
            },
            "blackboard": {
                "aka": ["board", "slate"],
                "text": "A real slate board, grey with decades of half-erased queries. In the top "
                        "corner, boxed and marked DO NOT WIPE, someone has written the order you "
                        "write the parts in: SELECT, FROM, JOIN, WHERE, GROUP BY, HAVING, ORDER BY, "
                        "LIMIT. LESSON shows what is on the rest of it today.",
            },
            "cabinets": {
                "aka": ["cabinet", "drawers", "files", "tables"],
                "text": "A practice set, identical to the ones upstairs down to the dent in the third "
                        "drawer. The labels are the same and so are the records. The only difference "
                        "is that nobody is waiting for the answer.",
            },
            "note": {
                "aka": ["card", "postcard", "paper"],
                "text": "A yellowed card pinned beside the blackboard, in a different hand: 'You "
                        "write SELECT first, but the terminal reads FROM first. It finds the "
                        "cabinet, then filters with WHERE, then groups, then HAVING, and only then "
                        "picks your columns. Sorting and LIMIT come last. That is why WHERE has "
                        "never heard of the names you invent in SELECT.'",
            },
            "chalk": {
                "aka": ["chalks", "box"],
                "text": "A cardboard box of white sticks, most of them broken to the length of a "
                        "thumb. There is one yellow stick at the bottom. It is being saved for "
                        "something.",
            },
            "duster": {
                "aka": ["dusters", "eraser", "rubber"],
                "text": "A felt block on a wooden back, so full of chalk that it adds more than it "
                        "removes. It has wiped away every mistake ever made in this room. It does "
                        "not hold them against anyone.",
            },
            "plant": {
                "aka": ["pot", "soil", "flowerpot"],
                "text": "A pot of soil on the windowless sill, with a label on a stick: PLANT "
                        "(PRACTICE). Nothing grows in it. Nothing is expected to, which in a way "
                        "makes it the healthiest plant in the building.",
            },
            "mug": {
                "aka": ["cup", "tea"],
                "text": "A chipped white mug on the corner of the desk, full of chalk stubs. Under "
                        "the dust you can make out the words PROPERTY OF THE THIRD FLOOR. You have "
                        "seen that chip before, or you will.",
            },
        },
        "npc": {
            "name": "the Chalk Keeper",
            "aka": ["keeper", "teacher", "instructor", "them", "person"],
            "desc": "A patient figure in a grey dust coat, white to the elbows, who seems to have "
                    "been here since the blackboard was installed. The Chalk Keeper has watched a "
                    "great many people forget a semicolon and has never once sighed about it.",
            "talk_idle": [
                "Run it and see. The terminal is the only one down here with opinions.",
                "Read the drill once more than feels necessary. It asks for exactly what it asks for.",
                "Type the whole query yourself. Hands remember what eyes only visit.",
                "A wrong answer costs nothing here. That is the entire point of a basement.",
                "SHEET has every pattern on one page. I wrote it in chalk first. Paper proved more durable.",
            ],
            "talk_boss": [
                "I hear there is a red folder waiting upstairs. It will keep. Folders do.",
                "Sharpening up before the priority case. Sensible. Most people go the other way round.",
                "The red ones are made of the same parts as these drills. There are simply more parts.",
            ],
            "talk_stuck": [
                "Compare the row count with what the drill asked for. Too many rows, too few, or the wrong ones.",
                "HINT is free down here. It always was. Pride is the only thing it costs.",
                "ANSWER shows a query that works. Type it in by hand, then change one thing and watch what moves.",
                "DESCRIBE the cabinet again. The column you want may not be called what you think it is called.",
            ],
            "talk_done": [
                "The board is full. You may repeat anything you like. Repetition is not failure, it is practice.",
                "Nothing left to chalk up. LESSONS will show you the lot, if you want to admire it.",
                "You know where the stairs are. Come back when something upstairs stops making sense.",
            ],
        },
    },
    0: {
        "art": (
            " ┌─────┐┌─────┐┌─────┐┌─────┐       ║\n"
            " │ [=] ││ [=] ││ [=] ││ [=] │       ║\n"
            " ├─────┤├─────┤├─────┤├─────┤       ║    ┌─────────┐\n"
            " │ [=] ││ [=] ││ [=] ││ [=] │       ║    │ >_      │\n"
            " ├─────┤├─────┤├─────┤├─────┤     ╔═╝    └─────────┘\n"
            " │ [=] ││ [=] ││ [=] ││ [=] │     ╚[ IN ]  ═════════\n"
            " └─────┘└─────┘└─────┘└─────┘"
        ),
        "look_extra": [
            "In the display case, something the house has invested in lights up, plays a tune, and stops.",
            "One cabinet drawer stands a finger's width open, and you are fairly sure you closed it.",
            "The light through the frosted window has moved one cabinet to the left.",
            "The tea trolley has been through and left a ring on your blotter as proof.",
            "The lift indicator at the north end is resting on a floor you have not seen.",
        ],
        "ambient": [
            "A courier signs in a parcel marked DIGITAL SUNDIAL, REVISED. It is dark in the corridor. It says 88:88.",
            "Two people wait at reception from the mullet barber. One has come about the front and one about the back.",
            "Far off, a dot-matrix printer starts a long report and takes its time about it.",
            "The pneumatic tube rattles. Whatever it carries is for some other desk.",
            "A tea trolley passes in the corridor, one wheel complaining the whole way.",
            "The lift goes by without stopping. Your badge is not yet a reason for it to stop.",
            "A cabinet drawer rolls shut somewhere down the row, on its own, with great dignity.",
            "The Registrar's keys jingle past behind you and fade towards the stairwell.",
            "A franking machine thumps in the post room next door. Thump. Thump. Pause. Thump.",
            "A telephone rings four times at an empty desk and gives up.",
            "The terminal's fan changes pitch, as if it had thought of something.",
            "Someone in the corridor asks whether NULL counts. Someone else says it depends.",
            "The carpet gives off a faint smell of old tea when the radiator comes on.",
            "A paper clip falls off your desk. You hear it land, and you never see it again.",
        ],
        "things": {
            "terminal": {
                "aka": ["screen", "computer", "keyboard", "monitor"],
                "text": "A beige box with a green screen and a cursor that blinks like a slow pulse. "
                        "It is wired to every cabinet in the building and can read all of them and "
                        "change none. A sticker on the side says ASK ME PRECISELY.",
            },
            "lift": {
                "aka": ["elevator", "doors", "panel"],
                "text": "Brass doors at the north end, with a floor indicator above them and a badge "
                        "slot beside them. The slot has a small red light. The light is not angry "
                        "with you. It is simply waiting for a priority folder to be closed.",
            },
            "cabinets": {
                "aka": ["cabinet", "drawers", "files", "tables"],
                "text": "Grey steel, four drawers high, running the length of the room. Each one "
                        "has a typed label and holds records that all share the same fields. TABLES "
                        "lists them. DESCRIBE reads the labels on one before you go rummaging.",
            },
            "tube": {
                "aka": ["pipe", "pneumatic", "canister"],
                "text": "A brass pipe that comes down through the ceiling and ends in a padded "
                        "tray by your desk. Requests arrive in it and answers leave by it. Somewhere "
                        "upstairs there is a person with two stamps, one red and one green, and no "
                        "strong feelings.",
            },
            "map": {
                "aka": ["atlas", "world", "wall map"],
                "text": "atlas",
            },
            "display": {
                "aka": ["case", "display case", "exhibits", "ventures", "sundial"],
                "text": "A glass case of things the house has put money into. A digital sundial, which "
                        "needs a lamp. A fork, from the soup machine. A wristwatch wearing a smaller "
                        "wristwatch. A single leg warmer, on hire. The card says PLEASE DO NOT TAP THE "
                        "GLASS and, underneath, ALL OF THESE SEEMED REASONABLE AT THE TIME.",
            },
            "noticeboard": {
                "aka": ["notices", "corkboard", "cork", "pins"],
                "text": "A cork board of fire drills and lost umbrellas. Three typed cards are "
                        "pinned in a row. 'WHERE chooses records before they are grouped. HAVING "
                        "chooses groups after.' 'An empty field is not zero, and it is not equal to "
                        "anything, itself included. Ask IS NULL.' 'COUNT(*) counts records. "
                        "COUNT(field) skips the blanks.'",
            },
            "window": {
                "aka": ["glass", "outside"],
                "text": "Frosted glass with wire in it. It lets in light and no information. A shape "
                        "that might be a pigeon sits on the far side most days.",
            },
            "carpet": {
                "aka": ["floor", "rug"],
                "text": "The colour of old tea, and in places the texture of it. A paler path has "
                        "been worn from the desk to the cabinets and back. You are deepening it.",
            },
            "plant": {
                "aka": ["spider", "pot", "leaves"],
                "text": "A spider plant on top of the end cabinet, green and rather pleased with "
                        "itself. One leaf has a brown tip. A card in the pot says WATER ME "
                        "WEDNESDAYS, and somebody evidently does.",
            },
            "mug": {
                "aka": ["cup", "tea"],
                "text": "A white mug with a chip in the rim, sitting on your desk as if it had "
                        "always been there. On the side, in faded letters: PROPERTY OF THE THIRD "
                        "FLOOR. This is the ground floor. Nobody has come for it.",
            },
        },
        "npc": {
            "name": "the Registrar",
            "aka": ["registrar", "them", "person", "boss", "keys"],
            "desc": "A brisk figure with a lanyard so full of keys that it announces them a corridor "
                    "in advance. The Registrar knows where every record in the building is kept and "
                    "considers telling you to be bad for your education.",
            "talk_idle": [
                "Read the request twice. The second reading is where the awkward word turns up.",
                "Before you query a cabinet, DESCRIBE it. Guessing at labels is how afternoons disappear.",
                "Start small. Five records with LIMIT, look at them, then ask the real question.",
                "An empty field is not a zero. People upstairs have been promoted for remembering that.",
                "If the request says each, it probably wants a GROUP BY. If it says only, it wants a WHERE.",
            ],
            "talk_boss": [
                "Red folder. Somebody upstairs is waiting on that one, so take longer over it, not less.",
                "Priority means read it three times instead of two. Close it and the lift will know you.",
                "The red ones use everything this floor has taught you. Nothing you have not already met.",
            ],
            "talk_stuck": [
                "Read the request again, slowly, and underline what it wants back. Then count your columns.",
                "How many rows came back? If you cannot say why it is that number, start there.",
                "DESCRIBE the cabinet. The field you are filtering on may not hold what its label suggests.",
                "The Training Room is downstairs and nothing counts against you there. TRAIN. No shame in it.",
            ],
            "talk_done": [
                "Nothing in your tray. I would enjoy it. It never lasts.",
                "CASES shows the board. Anything still open on it is yours for the asking.",
                "A quiet desk is a good time to go downstairs and sharpen something. TRAIN.",
            ],
        },
    },
    1: {
        "art": (
            " ┌──────────────────────────────────────┐\n"
            " │        COUNT  WHAT  YOU  MEAN        │\n"
            " └──────────────────────────────────────┘\n"
            "   ┌──┐┌──┐      ┌──┐┌──┐      ┌──┐┌──┐\n"
            "   │A ││B │      │A ││B │      │A ││B │\n"
            "   └──┘└──┘      └──┘└──┘      └──┘└──┘\n"
            "  ══════════    ══════════    ══════════\n"
            "   │      │      │      │      │      │"
        ),
        "look_extra": [
            "The strip light over the third row has started to flicker in a rhythm you can almost count.",
            "Somebody has added a second underline to the word MEAN on the whiteboard.",
            "The two ledgers on the next desk have been swapped over, which settles nothing.",
            "An adding machine at the far end has run out of paper and nobody has noticed yet.",
        ],
        "ambient": [
            "A strip light buzzes, flickers, and thinks better of it.",
            "Somebody on the telephone says: no, the soup machine comes with a fork. Yes. We knew that when we invested.",
            "Two desks away, an adding machine chatters through a column and rings up a total.",
            "A colleague mutters that the total is exactly double. Then, more quietly: oh.",
            "Three people are carrying toasters to the strongroom. One of them says that it is a repayment.",
            "Somebody in the corner starts to clap, slowly, and keeps it up for a minute. A clerk writes down: one minute.",
            "Someone closes a ledger with the heavy thump of a person who is not finished with it.",
            "The whiteboard pen squeaks. It has been running out since the spring.",
            "A voice across the room asks which side of the join keeps the strays. Nobody is certain.",
            "A chair rolls back, a drawer opens, a biscuit tin is consulted, the chair rolls in.",
            "A telephone rings. It is somebody who dialled the wrong hotline, asking for the hotline for that.",
            "The lift doors open at the north end. Nobody gets out. They close again.",
            "A telephone is answered with the single word: reconciling.",
            "Somebody further down the row is counting under their breath, and has started again.",
            "The pneumatic tube thumps into a tray on the far side of the pool. Heads turn. Not yours.",
            "A sheet of copy paper drifts off a desk and lands face down, keeping its copy to itself.",
        ],
        "things": {
            "terminal": {
                "aka": ["screen", "computer", "keyboard", "monitor"],
                "text": "The same beige model as downstairs, one of thirty. This one has a strip of "
                        "tape across the top of the screen: HOW MANY ROWS DID YOU EXPECT. The "
                        "question mark has worn off, which makes it sound more like an order.",
            },
            "lift": {
                "aka": ["elevator", "doors", "panel"],
                "text": "The doors stand at the north end, between a coat stand and a fire bucket. "
                        "The indicator shows this floor. The badge slot will want a closed priority "
                        "folder before it shows the next.",
            },
            "whiteboard": {
                "aka": ["board", "graffiti", "writing"],
                "text": "COUNT WHAT YOU MEAN, in capitals, underlined. Beneath it, smaller and in "
                        "several hands: 'Join one record to many and it comes back many times. Add "
                        "it up after that and you have counted it once per match.' And lower still: "
                        "'Total each side first, then join the totals.'",
            },
            "catalogue": {
                "aka": ["catalog", "mechanisms", "napkin", "brochure"],
                "text": "Ways to Pay, spring edition, left here by somebody with a telephone. Twenty-four of "
                        "them. A plain loan. A bond that never grows up. Shares in the left half of the business. A guarantee "
                        "that holds on Tuesdays. An IOU, on the napkin itself, stapled in. On the back it says: ALL "
                        "TERMS ARE IN THE MECHANISMS CABINET, WHERE THEY CANNOT SPILL.",
            },
            "ledgers": {
                "aka": ["ledger", "books", "book"],
                "text": "Two to a desk, bound in green cloth, one marked A and one marked B. They "
                        "describe the same things from different ends and are connected only by a "
                        "shared number in the margin. Whether they agree depends on how you put "
                        "them side by side.",
            },
            "desks": {
                "aka": ["desk", "rows", "pool"],
                "text": "Thirty desks in five rows, each with a blotter, a lamp, and two ledgers. "
                        "Yours is the one with a clear view of the whiteboard. You are not sure "
                        "whether that is a privilege or a hint.",
            },
            "lights": {
                "aka": ["light", "strip", "striplights", "lamp"],
                "text": "Long tubes in metal troughs that make everybody look slightly "
                        "double-entered. One flickers. A maintenance request for it was filed in "
                        "duplicate, and the two copies are still being reconciled.",
            },
            "postit": {
                "aka": ["sticker", "memo", "note"],
                "text": "A yellow square stuck to the edge of your desk by a previous occupant: 'A "
                        "LEFT JOIN keeps the records with no partner. A WHERE on the partner's side "
                        "quietly throws them out again. Put that condition in the ON, or ask for "
                        "IS NULL on purpose.'",
            },
            "plant": {
                "aka": ["spider", "pot", "leaves"],
                "text": "A spider plant on the windowsill, the same kind as the one in the Registry, "
                        "possibly the same one. It is drooping. Two different people water it, each "
                        "believing the other does not, and it is slowly being counted twice.",
            },
            "mug": {
                "aka": ["cup", "tea"],
                "text": "The chipped white mug is on your new desk. You did not bring it up. "
                        "PROPERTY OF THE THIRD FLOOR, it still says, and it is now one floor nearer "
                        "to being right.",
            },
        },
        "npc": {
            "name": "the Ledger Clerk",
            "aka": ["clerk", "colleague", "neighbour", "them", "person"],
            "desc": "The occupant of the next desk, in sleeve garters and an eyeshade, with a pencil "
                    "behind each ear in case one disagrees with the other. The Ledger Clerk has "
                    "never accepted a total without asking what it was a total of.",
            "talk_idle": [
                "Before you join two cabinets, ask how many records on each side share the key. One? Several?",
                "Count the rows before the join and after it. If the number grew, find out why before you sum.",
                "A total that is suspiciously round, or suspiciously double, usually is.",
                "Give the cabinets short names when you join them. It is 1986 and typing is still by hand.",
                "COUNT of what, exactly. Rows, or distinct things. The whiteboard is not there for decoration.",
            ],
            "talk_boss": [
                "The red folder. I would check every join in it for records that come back more than once.",
                "Priority work. Build it one join at a time and look at the rows after each. Then the lift.",
                "Whoever sent that one down will check the total. So check it first, by another route.",
            ],
            "talk_stuck": [
                "Read the request again and ask what one row of the answer stands for. Then see if yours does.",
                "How many rows came back, and how many did you expect. That gap is the whole conversation.",
                "DESCRIBE both cabinets and find the field they share. Join on that and nothing cleverer.",
                "The Training Room does joins in its last lessons. Ten minutes downstairs is not a demotion.",
            ],
            "talk_done": [
                "All square on this floor. I have checked it twice, from both ledgers.",
                "Nothing open. CASES will tell you if the board disagrees with me, and I would want to know.",
                "A balanced day. Go and look out of the window. It is the one thing here nobody counts.",
            ],
        },
    },
    2: {
        "art": (
            "  ┌───────┐   ┌───────┐   ┌───────┐   ┌───────┐\n"
            "  │   |   │   │     / │   │       │   │   |   │\n"
            "  │   •── │   │   •   │   │ ──•   │   │   •   │\n"
            "  │       │   │       │   │   |   │   │  /    │\n"
            "  └───────┘   └───────┘   └───────┘   └───────┘\n"
            "    10:04       10:06       10:01       10:05\n"
            "  ┌──────────────────────────────────────────┐\n"
            "  │ MON  TUE  WED  THU  FRI  ░░░  ░░░   1986 │\n"
            "  └──────────────────────────────────────────┘"
        ),
        "look_extra": [
            "One of the dozen clocks has stopped, and the other eleven seem to be ticking around it.",
            "A page has been torn off the big wall calendar, though you could not say which day went.",
            "Rain has started on the window, or has only just become audible between ticks.",
            "The calendar for a year that has not happened yet has a dentist's appointment on it.",
        ],
        "ambient": [
            "A dozen clocks tick. For one second they agree, and then they resume their differences.",
            "An alarm clock goes off on a far shelf and apologises. It is one of ours.",
            "Rain runs down the window in rows, each drop overtaking the one before it.",
            "The telex in the corner wakes, types a single line, and goes back to sleep.",
            "A date stamp comes down three times in quick succession. Somebody is catching up.",
            "A cuckoo clock strikes a quarter past something. No other clock supports it.",
            "A colleague asks the room whether the 10th comes before the 2nd. As text, it does.",
            "A calendar page turns in a draught that you cannot otherwise feel.",
            "The Timekeeper winds a clock, listens to it, and winds it back a little.",
            "A pencil rolls across a wall planner and stops on a Thursday.",
            "Someone says: previous row, not previous day. There is a long silence of understanding.",
            "The lift arrives, waits exactly as long as it always waits, and leaves.",
            "An egg timer rings on a far desk. Nobody admits to it.",
        ],
        "things": {
            "terminal": {
                "aka": ["screen", "computer", "keyboard", "monitor"],
                "text": "Your terminal has come up with you, or one exactly like it has. The clock "
                        "in the corner of the screen is the only one in the room that claims to be "
                        "certain. Someone has taped a note under it: A DATE IS NOT A STRING, "
                        "WHATEVER IT IS WEARING.",
            },
            "lift": {
                "aka": ["elevator", "doors", "panel"],
                "text": "The lift doors, with a small clock set into the wall above them showing "
                        "the average waiting time. It is not flattering. The badge slot glows red "
                        "until this floor's priority folder is closed.",
            },
            "clocks": {
                "aka": ["clock", "cuckoo", "dials"],
                "text": "Twelve of them, no two alike, each a little ahead of or behind its "
                        "neighbour. Nobody has ever asked which one is right. What gets asked "
                        "here is which came first, and by how much.",
            },
            "calendars": {
                "aka": ["calendar", "planner", "wall", "walls"],
                "text": "Every wall is papered with them: wall planners, tear-off blocks, a perpetual "
                        "one in brass. Several are for years that have not happened yet. In one "
                        "margin, in pencil: 'A date written as text sorts like text. Turn it into "
                        "a real date before you compare, subtract, or put in order.'",
            },
            "blotter": {
                "aka": ["desk", "scribble", "scribbles"],
                "text": "The blotter on your desk is covered in a predecessor's handwriting. 'A "
                        "window function adds a column. It does not take rows away.' Below that: "
                        "'PARTITION BY says whose turn it is. ORDER BY says in what order.' And at "
                        "the bottom, underlined: 'You cannot filter on it in the same breath. Name "
                        "the step with WITH, then filter the step.'",
            },
            "window": {
                "aka": ["glass", "rain", "outside"],
                "text": "A tall sash window that looks out on rooftops and weather. It is usually "
                        "raining, or about to, or only just finished. The drops run down in "
                        "sequence and you catch yourself ranking them.",
            },
            "telex": {
                "aka": ["teleprinter", "printer", "tape"],
                "text": "A grey machine on a stand, trailing paper into a wire basket. It prints "
                        "the date and time at the top of everything, in a format that changes "
                        "without warning. The basket is full of people's attempts to cope.",
            },
            "plant": {
                "aka": ["spider", "pot", "leaves"],
                "text": "The spider plant, or its twin, on a filing shelf. It is brown now and "
                        "leaning. A note in the pot says WATER THURSDAY, and going by the wall "
                        "calendars that was several Thursdays ago, though nobody has worked out "
                        "exactly how many.",
            },
            "mug": {
                "aka": ["cup", "tea"],
                "text": "The chipped mug has arrived before you this time and is sitting by the "
                        "terminal. PROPERTY OF THE THIRD FLOOR. It has left a row of tea rings "
                        "across the blotter, each one a little fainter than the last.",
            },
        },
        "npc": {
            "name": "the Timekeeper",
            "aka": ["timekeeper", "keeper", "colleague", "them", "person"],
            "desc": "A calm figure with a watch on each wrist and a third on a chain, who consults "
                    "none of them. The Timekeeper is never late and never early and regards both "
                    "as failures of arithmetic.",
            "talk_idle": [
                "Ask what the request means by first. Earliest date, or first in some other order. It matters.",
                "Look at how the date is stored before you trust it. DESCRIBE will tell you what it really is.",
                "When a query grows past a screen, break it into named steps with WITH. Then read it aloud.",
                "A running total is only a sum that remembers where it has been.",
                "To compare a row with the one before it, you need to say what before means. ORDER BY, inside OVER.",
            ],
            "talk_boss": [
                "The red folder is on your desk and the clocks are all watching. Take your time anyway.",
                "Priority. Build it in steps, check each step's rows, and only then put the steps together.",
                "Whatever that one asks, settle the dates first. Everything after stands on them.",
            ],
            "talk_stuck": [
                "Read the request again and find the time words. Before, since, per year, latest. One is the key.",
                "Count the rows that came back. One per thing, or one per thing per period. Which was wanted?",
                "DESCRIBE the cabinet and look hard at the date fields. Text that looks like a date is still text.",
                "Nobody will time you in the Training Room. TRAIN, ten minutes, and come back up.",
            ],
            "talk_done": [
                "Nothing due. An unusual state of affairs. I would not rely on it lasting.",
                "You are, for the moment, up to date. I do not say that often in this room.",
                "No folder open on this floor. The board has the rest, in order. CASES.",
            ],
        },
    },
    3: {
        "art": (
            " ╔═════════════════════════════════════════════╗\n"
            " ║ [ 12 ] [ 12 ] [ XII ] [    ] [ 14 ]  ░░▒▒▓▓ ║\n"
            " ║═════════════════════════════════════════════║\n"
            " ║ [ A-F ] [ A-G ] [ H ] [ misc ]   ░░░▒▒▒▓▓▓█ ║\n"
            " ║═════════════════════════════════════════════║\n"
            " ║ [ 1979 ] [ 1979 (2) ] [ etc ]  ░░░░▒▒▒▒▓▓▓█ ║\n"
            " ╚═════════════════════════════════════════════╝\n"
            "        ( O )═══          □ ─ □ ─ □   □"
        ),
        "look_extra": [
            "The dark at the back of the shelves seems a box or two nearer than it was.",
            "The magnifying glass has moved to the other side of the desk, lens down.",
            "A new index card has appeared in the family tree, connected to nothing so far.",
            "Dust has settled on everything except one box, which someone has recently had down.",
        ],
        "ambient": [
            "Somewhere back in the shelves, a box is slid out, considered, and slid back.",
            "The library ladder rolls a few feet along its rail by itself and stops.",
            "A reading lamp deep in the stacks clicks on, lights one box, and clicks off.",
            "Dust drifts through the cone of your desk lamp, in no hurry to be catalogued.",
            "An index card slips from the family tree and lands face down. It could be anyone's parent.",
            "The Archivist's footsteps go away down one aisle and come back, sooner, down another.",
            "A voice in the stacks reads out a box number, then the same box number, differently.",
            "A draught from nowhere lifts the corner of every loose sheet on the floor at once.",
            "Somebody counts a run of boxes aloud, stops at a gap, sighs, and starts a new run.",
            "A length of string snaps somewhere among the index cards. A small branch swings loose.",
            "The lift is audible only as a faint hum up here, like a thought in another room.",
            "A rubber stamp comes down on a box lid: DUPLICATE. A moment later, it comes down again.",
        ],
        "things": {
            "terminal": {
                "aka": ["screen", "computer", "keyboard", "monitor"],
                "text": "The terminal sits in a pool of lamplight at the mouth of the shelves, its "
                        "green glow reaching about as far as the second aisle. A card propped "
                        "against it reads: THE SAME THING TWICE IS NOT TWO THINGS.",
            },
            "lift": {
                "aka": ["elevator", "doors", "panel"],
                "text": "The lift doors are half hidden behind a trolley of unsorted boxes. Above "
                        "them the indicator has one position left that you have not seen lit. The "
                        "badge slot is waiting on a red folder, as ever.",
            },
            "shelves": {
                "aka": ["shelf", "stacks", "aisles", "aisle", "dark"],
                "text": "Steel shelving, floor to ceiling, running back until the light gives up. "
                        "The aisles are numbered, with gaps where numbers ought to be. On the end "
                        "of the nearest one somebody has chalked: 'To find the runs, number every "
                        "row in order and subtract that from the value. Whatever stays the same "
                        "belongs together.'",
            },
            "boxes": {
                "aka": ["box", "labels", "label", "cartons"],
                "text": "Grey archive boxes, each labelled twice by two different people who never "
                        "met. Some of them hold the same papers as their neighbours. A slip taped "
                        "to one lid says: 'Before you throw out a duplicate, decide which fields "
                        "make two records the same. Then keep one of each and say which one.'",
            },
            "cards": {
                "aka": ["card", "tree", "family", "index", "string"],
                "text": "A family tree of index cards pinned to a long board and joined with "
                        "string. Each card names its parent, and half the parents are missing. A "
                        "typed card at the root says: 'Start from the ones with no parent. Then "
                        "find whoever points at those, and again, until nobody new turns up. A "
                        "search with no way to stop is not a search.'",
            },
            "glass": {
                "aka": ["magnifier", "magnifying", "lens", "loupe"],
                "text": "A brass-handled magnifying glass, heavier than it looks. Through it, two "
                        "labels that seemed identical turn out to differ by a trailing space and a "
                        "capital letter. You put it down more carefully than you picked it up.",
            },
            "ladder": {
                "aka": ["steps", "rail", "rails"],
                "text": "A wooden library ladder on a brass rail. Tied to the third rung is a "
                        "luggage tag: 'Turning rows into columns is only grouping, with one "
                        "conditional total for each column you want. PIVOT is the same job in "
                        "its Sunday clothes.'",
            },
            "plant": {
                "aka": ["spider", "pot", "leaves"],
                "text": "There is no plant on this floor. There is a flat archive box labelled "
                        "PLANT, SPIDER, ONE, and beside it a second box labelled SPIDER PLANT (1). "
                        "Inside the first is a pressed brown leaf. You suspect the second holds "
                        "the same leaf.",
            },
            "mug": {
                "aka": ["cup", "tea"],
                "text": "The chipped mug is on your desk. PROPERTY OF THE THIRD FLOOR, and for "
                        "once it is on the third floor. It looks no happier. On the shelf behind "
                        "you there is a mug-shaped ring in the dust, and you decide to leave things "
                        "as they are.",
            },
        },
        "npc": {
            "name": "the Archivist",
            "aka": ["archivist", "keeper", "colleague", "them", "person"],
            "desc": "A soft-spoken figure in cotton gloves and a cardigan the colour of the boxes, "
                    "who appears from whichever aisle you are not looking down. The Archivist "
                    "has never thrown anything away, including several things that were the "
                    "same thing.",
            "talk_idle": [
                "Nothing here is lost. Some of it is merely filed twice, or under its own child.",
                "Look at a handful of raw records before you trust a label. Labels were written by people.",
                "If two records look alike, ask which fields would have to match for them to be one thing.",
                "A tree is only a list where each line knows its parent. Follow that one field and be patient.",
                "When the request wants columns you do not have, it usually wants rows you do, turned on their side.",
            ],
            "talk_boss": [
                "A red folder, in here. Handle it by the edges. Check for duplicates before you count anything.",
                "Priority. Whoever wants it has waited some years already, so a careful hour is no insult.",
                "That one will take every tool on this floor. Lay them out in steps. Then the lift, and the sky.",
            ],
            "talk_stuck": [
                "Read the request again as if it were a label on a box. What exactly does it say is inside?",
                "How many rows came back? More than there are real things means something is in there twice.",
                "DESCRIBE the cabinet, then look for the field that points at another record in the same cabinet.",
                "The Training Room is still there, at the bottom of the building. Old ground is not wasted ground.",
            ],
            "talk_done": [
                "Everything on this floor is where it belongs. I shall not sleep, but that is unrelated.",
                "No open folders. If you want something to do, the shelves always have a little more dark.",
                "All filed. Once, each. I checked.",
            ],
        },
    },
    4: {
        "art": (
            "      *              ·             *        ·\n"
            "  ·          *               ·\n"
            "             _________________________\n"
            "            /   ┌───┐        ┌───┐   /\n"
            "           /    │   ├────────┤   │  /\n"
            "          /     └───┘        └───┘ /\n"
            "         /________________________/\n"
            "  ▄▄▄▄▄▄▄▄▄▄│▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄│▄▄▄▄▄▄▄▄▄▄▄▄"
        ),
        "look_extra": [
            "The wind has turned and the weather vane has turned with it, after a short argument.",
            "A cloud the shape of a filing cabinet is crossing slowly from west to east.",
            "One of the brass paperweights has been moved to hold down a different corner.",
            "A pigeon is standing on the parapet, looking at the drawings with its head on one side.",
        ],
        "ambient": [
            "The wind lifts a corner of the top drawing. A brass paperweight holds its ground.",
            "A pigeon lands on the parapet, inspects the plans, and leaves without comment.",
            "The weather vane creaks round to a new opinion.",
            "The lift machinery hums in its housing, taking somebody else to somewhere lower.",
            "A pencil rolls down the slope of the drafting table and stops against the ledge.",
            "Rain patters on the awning over the terminal, briefly, and then thinks better of it.",
            "The Surveyor rubs out a line, blows away the crumbs, and draws it again somewhere else.",
            "A cloud passes over. For a moment the terminal is the brightest thing on the roof.",
            "Far below, very faintly, a tea trolley rattles. It has never been known to come up here.",
            "The flag on the pole snaps once in a gust and hangs still.",
            "A sheet of tracing paper escapes over the edge and sails off towards the horizon.",
            "A skylight opens below. A dozen clocks can be heard, disagreeing, and it shuts again.",
        ],
        "things": {
            "terminal": {
                "aka": ["screen", "computer", "keyboard", "monitor"],
                "text": "Your terminal stands under a canvas awning, its cable running away through "
                        "a skylight to the cabinets below. The screen is harder to read in daylight. "
                        "Up here that hardly matters, since the questions are about the cabinets "
                        "themselves and how they came to be that shape.",
            },
            "lift": {
                "aka": ["elevator", "doors", "housing", "machinery"],
                "text": "The lift comes up into a small brick housing with a tin roof, and the "
                        "doors open straight onto the sky. The indicator has run out of positions. "
                        "There is no badge slot on this side. Nobody thought one would be needed.",
            },
            "table": {
                "aka": ["drafting", "drawings", "drawing", "plans", "blueprints"],
                "text": "A tilted drafting table covered in plans of the cabinets downstairs, some "
                        "as they are and some as they might have been. In one corner, in neat "
                        "architect's capitals: 'EVERY FIELD SHOULD DESCRIBE THE KEY, THE WHOLE KEY, "
                        "AND NOTHING BUT THE KEY.'",
            },
            "sky": {
                "aka": ["clouds", "cloud", "view", "horizon", "wind", "stars"],
                "text": "A great deal of it, in every direction, and none of it filed. The view "
                        "runs out over rooftops to a horizon with no particular features. After "
                        "four floors of cabinets it is restful to look at something with no "
                        "columns.",
            },
            "parapet": {
                "aka": ["wall", "edge", "ledge", "scratches"],
                "text": "A low brick wall around the edge of the roof, warm when the sun has been "
                        "on it. Somebody has scratched into the coping stone with a compass point: "
                        "'A key is a promise. One row, one thing, and no two rows the same thing.'",
            },
            "vane": {
                "aka": ["weathervane", "weather", "arrow", "pole", "flag"],
                "text": "A copper weather vane on top of the lift housing, in the shape of an arrow "
                        "between two boxes. It points from one to the other whichever way the wind "
                        "blows. You realise after a while that it is a foreign key.",
            },
            "tin": {
                "aka": ["pencils", "pencil", "instruments", "compass", "ruler"],
                "text": "A flat tin of drawing instruments: compasses, a set square, pencils "
                        "sharpened to a threat. Inside the lid is a slip of paper: 'Write a fact "
                        "down in two places and one day the two places will disagree. Store it "
                        "once. Point at it from everywhere else.'",
            },
            "plant": {
                "aka": ["spider", "pot", "leaves", "shoot"],
                "text": "A terracotta pot in the lee of the parapet, with a familiar card in it, "
                        "the ink long since run. Out of the brown stump of a spider plant a single "
                        "green shoot is coming up. Nobody waters it. It turns out it only ever "
                        "needed the rain.",
            },
            "mug": {
                "aka": ["cup", "tea"],
                "text": "The chipped white mug is holding down the corner of a drawing. PROPERTY "
                        "OF THE THIRD FLOOR, it says, to the open sky. It has rainwater in it and "
                        "one pencil, and gives every sign of having stopped travelling.",
            },
        },
        "npc": {
            "name": "the Surveyor",
            "aka": ["surveyor", "draughtsperson", "colleague", "them", "person"],
            "desc": "A weathered figure in an oilskin with a pencil stub and a folding rule, who "
                    "looks at the building the way other people look at a first draft. The "
                    "Surveyor has never run a query in anger and can tell you why most of "
                    "them were necessary.",
            "talk_idle": [
                "Ask what each record is a record of. If the answer takes two sentences, it is two cabinets.",
                "Find the key first. What makes one row itself and not its neighbour. The rest follows from that.",
                "If a field depends on only part of the key, or on another field, it is living in the wrong drawer.",
                "Redundancy is not wicked. It is a decision. Up here the question is whether anybody actually made it.",
                "Every awkward query you wrote downstairs is a drawing waiting to be tried up here.",
            ],
            "talk_boss": [
                "A red folder, weighted down so it stays. The lift goes no higher. The title on your badge does.",
                "The last priority in the building. Draw it out on paper before you type a word of it.",
                "That one asks how else it could be built. You have spent four floors finding out how it is.",
            ],
            "talk_stuck": [
                "Read the request again. It may be asking about the shape of the data, not for a number out of it.",
                "Count the rows, then count the distinct keys. If those two differ, you have found the subject.",
                "DESCRIBE the cabinet and ask of each field in turn: what does this one depend on?",
                "The stairs still go all the way down. The Training Room is where every one of these habits started.",
            ],
            "talk_done": [
                "Nothing on the table. Look at the view. You have earned a horizon.",
                "No open folders. Up here that means the drawing is finished, which I have seen only once before.",
                "Done, for now. Buildings are never finished. They are only handed over.",
            ],
        },
    },
}

LIFT = [
    " The doors close with a sigh. A tune plays through a small\n"
    " brass grille, almost a tune you know.\n"
    " The indicator needle creeps round by one.\n"
    " The doors open.",

    " Someone is already in the lift, holding a single folder\n"
    " against their chest. They look at the floor indicator.\n"
    " You look at the floor indicator.\n"
    " It obliges you both, eventually.",

    " The lift considers your badge for a moment longer than is\n"
    " comfortable. Then a relay clicks, and the floor presses\n"
    " gently up against your shoes.\n"
    " A bell rings once.",

    " A tea trolley is in the lift, unattended, one cup poured.\n"
    " You stand beside it and say nothing. It says nothing.\n"
    " The cables hum. The cup does not spill.\n"
    " The doors open and the trolley stays where it is.",

    " The muzak is a waltz played on what may be a telephone.\n"
    " Halfway up, the light flickers and the waltz skips a bar.\n"
    " Neither of you mentions it.\n"
    " The needle settles. The doors part.",

    " On the wall of the lift is a certificate of inspection,\n"
    " signed, countersigned, and stamped in duplicate.\n"
    " You have time to read all of it, and then the date.\n"
    " The lift stops as if it had always meant to.",
]

TUBE_WRONG = [
    "THUNK. The tube returns your printout with a red stamp:",
    "CLUNK. The canister drops back into the tray. Inside, your printout, stamped in red:",
    "A pause, a rattle, and your printout comes back down wearing a red stamp:",
    "THUD. Somebody upstairs has given this very little thought and one red stamp:",
    "The tube coughs. Your printout slides out, still warm, with a red stamp across it:",
    "It is back sooner than you hoped. The red ink is not quite dry:",
    "THUNK. The canister has come down harder than it went up. The stamp is red:",
    "The tube hands your printout back, folded once, with a red stamp on the fold:",
    "A long rattle, growing nearer. The canister lands, and the news in it is red:",
    "CLUNK. Your printout returns, and with it a red stamp pressed rather firmly:",
]

TUBE_RIGHT = [
    "DING. A green slip comes back:",
    "DING. The canister comes down light as anything. Inside, a green slip:",
    "A bell rings somewhere upstairs. A moment later, a green slip flutters into the tray:",
    "The tube purrs. Out slides a green slip, neatly torn along the perforation:",
    "DING. Somebody upstairs has reached for the other stamp. The slip is green:",
    "A soft rattle, and the canister settles in the tray. The slip inside is green:",
    "DING. The green ones always seem to come down more quietly:",
    "The tube delivers a single green slip, initialled by someone you will never meet:",
    "A bell, a pause, and then the canister. You open it. Green:",
    "DING. Your printout does not come back. A green slip comes in its place:",
]

DRILL_RIGHT = [
    "Correct. Chalk dust settles.",
    "Correct. A tick on the board.",
    "Yes. The chalk moves on.",
    "That is it exactly.",
    "Right. The Chalk Keeper nods.",
    "Correct. One line wiped clean.",
    "Just so. Next line.",
    "Correct. The radiator approves.",
    "Yes. Neatly asked.",
    "Right. A small chalk tick.",
    "Correct. The duster stays down.",
    "Quite right. Onwards.",
]

DRILL_WRONG = [
    "Not yet. The Chalk Keeper taps the board:",
    "Nearly. The chalk hovers over one thing:",
    "Not quite. Here is where it differs:",
    "Close enough to learn from. The board says:",
    "Not this time. A small note in chalk:",
    "A good try. The Chalk Keeper writes underneath:",
    "Almost. One thing to look at:",
    "Not yet, and no harm done. The difference is this:",
]

QUIT_LINES = [
    "You switch off the terminal. The green glow fades slowly.",
    "You switch off the terminal. A single green dot lingers in the middle of the screen, then goes.",
    "You put the cover on the keyboard and push in your chair. The cabinets will keep.",
    "You hang your badge on its hook. Behind you the terminal ticks as it cools.",
    "You turn off the desk lamp. The screen stays green a moment longer, out of habit.",
    "You square the folders in your tray and switch off. The tube rattles once more, for someone else.",
    "The terminal winds down with a falling whine. The building carries on humming without you.",
    "You switch off. Your reflection replaces the cursor, looking, on the whole, slightly more senior.",
]

MORNING = [
    "The strip lights come on one at a time, as if taking attendance.",
    "The building hums the way it hums before anyone has asked it anything.",
    "Your terminal warms up with a rising whine and a smell of hot dust.",
    "A fresh sheet has been put on your blotter. The old tea ring has been moved onto it.",
    "The cabinets stand where you left them. You find this reassuring, on the whole.",
    "Somewhere above you the pneumatic tube clears its throat.",
    "Your badge is on its hook. Your chair is at the height you did not leave it at.",
    "The lift is already going up and down, practising.",
    "A tea trolley has been past. The evidence is still warm.",
    "The cursor is blinking when you sit down. It has been blinking the whole time.",
]

VERBS = {
    "take": "It belongs to the building. Most things here do, and the rest are on loan.",
    "get": "You would have to sign for it, in triplicate, and the form is in a cabinet.",
    "drop": "You put nothing down. You came in with a badge and you are keeping it.",
    "eat": "The biscuits are kept on another floor, under a label you have not found yet.",
    "drink": "The tea trolley is not here. It never is at the moment you think of it.",
    "open": "It is not that kind of thing. For cabinets, try DESCRIBE and the cabinet's name.",
    "close": "It was already closed, or it was never yours to close.",
    "push": "You push. It has been in that position since 1979 and sees no reason to move.",
    "pull": "You pull. Nothing comes away in your hand, which in this building counts as a success.",
    "read": "There is a good deal to read here. CASE reads the folder. EXAMINE reads most other things.",
    "kick": "You consider kicking it. The terminal's cursor blinks at you, evenly. You reconsider.",
    "sing": "You hum a few bars. Somewhere a colleague taps a pencil, not quite in time.",
    "dance": "You shuffle once on the spot. The carpet absorbs it without comment.",
    "sleep": "You close your eyes for a moment. When you open them the cursor is still waiting.",
    "wait": "Time passes. A clock ticks somewhere, a pipe knocks, and the cursor blinks on.",
    "jump": "You jump. You come down in the same place, on the same floor, at the same rank.",
    "shout": "Your voice goes down the room and comes back with nothing attached to it.",
    "pray": "Nobody upstairs takes requests in that form. They prefer a well-formed question.",
    "smell": "Dust, warm electronics, copy paper, and tea that was made some time ago.",
    "listen": "The hum of the terminal. Further off, a printer. Further still, the lift, going to someone else.",
    "inventory_empty": "You are carrying a badge, a pencil, and a growing suspicion about NULL.",
    "sit": "You are already sitting. It is that sort of job.",
    "stand": "You stand up, look over the cabinets, see more cabinets, and sit down again.",
    "wave": "You wave. Nobody waves back. A strip light flickers, though it may be coincidence.",
    "kiss": "It is a filing cabinet. It has had worse days, though not many.",
    "break": "It was built to outlast you, and it has been inventoried.",
    "use": "Use it how? The terminal answers to SQL. Most other things here answer to nobody.",
    "give": "Nobody here wants it. What they want from you travels by pneumatic tube. SUBMIT.",
    "think": "You think. It helps a little. Running a small query and looking at it helps more.",
    "swear": "The terminal has heard worse, mostly at about this stage of a join.",
    "hello": "Hello. The cabinets do not reply, but the cursor blinks in a friendly enough way.",
    "thanks": "You are welcome. It is noted, though not in any cabinet you can reach.",
    "sorry": "No apology needed. The stamps upstairs are red and green, and neither one holds a grudge.",
    "why": "Because somebody upstairs asked. It is rarely more complicated than that.",
    "who": "You are the newest name on the staff list. STATUS has the details.",
    "where": "You are at your desk. LOOK will tell you which desk, and CASES what is on the board.",
    "plugh": "A hollow voice says: wrong building.",
    "sudo": "You have a badge, not a throne. The terminal remains read-only.",
}

# The warm-up offer at the desk. {n} becomes "five old ones"; the game adds how to answer.
WARMUP_OFFER = [
    "A chalky note has come up the stairs: the Chalk Keeper has left {n} on the board.",
    "There is chalk dust on your blotter, and a note: {n}, back on the board downstairs.",
    "The Chalk Keeper has left {n} on the board, and has let it be known.",
    "A slip in a chalky envelope: \"{n}, on the board, when convenient.\" It is underlined.",
]

# Said once, when the last item on today's shift card is ticked.
SHIFT_OVER = [
    "Everything on today's card has a tick against it. You could go home. Nobody would check.",
    "The card is full of ticks. Somewhere a time clock stamps something on your behalf.",
    "That is the day's work, by any reasonable definition, and this building has several.",
    "Three corridors away, someone crosses your name off a list. It is the good kind of list.",
    "The card is done. The cabinets relax slightly, in the way of furniture that has been useful.",
    "Today's card, ticked from top to bottom. The radiator gives one approving knock.",
]

# The world the records are about, as it hangs on the Registry wall (EXAMINE MAP, or ATLAS anywhere).
# The same map is drawn in docs/art/world.svg. The countries are listed in records/world.csv.
ATLAS_MAP = """
               ▒▒▒▒▒▒
          ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒                         ■■       ■
         ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒       ^^^^^^^^^         ■        ■
     ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒        ^ VECTOR ALPS ^      STATIC SEA
    ▒ NEON STRAND ▒▒▒▒       ^^^^^^^^^^^^^^^^^        ■■■   ■■■
     ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒        ^^^^^^^^^^^^^^^^^^
     ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒         ^^^^^^^^      ^         ■■     ■■
     ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒                                ■■ ■■■
     ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒             ==========          ■      ■■■
      ▒▒▒▒▒▒▒▒▒▒▒▒            ===============       ■■   ■■  ■
        ▒▒▒▒▒▒▒▒▒▒           =================      ■■       ■■■
         ▒▒▒▒▒▒▒▒▒▒▒        === CHROME BELT ===      ■  ■■■  ■■
         ▒▒▒▒▒▒▒▒▒▒▒▒       ===================    ■■■   ■■  ■
        ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒     ==================    ■   ■■■ ■■■■■■
          ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒   =========           ■■■ ■■  ■■■■■ ■
            ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒==  ==          ■■ ■■■ ■■■■■ ■ ■■■■
                ▒▒▒▒▒▒▒▒▒▒▒▒                     ■  ■■       ■
                        ▒▒
"""

ATLAS = [
    'The Neon Strand (NEON) is the long coast in the west. Thirty-six countries, all of them still up.',
    'The Vector Alps (VECT) are in the north. Twelve countries, mostly outline.',
    'The Chrome Belt (CHRM) lies below them. Seventeen countries, polished weekly.',
    'The Static Sea (STAT) is everything to the east. Thirty-one island countries, reception permitting.',
    'Income is measured in lights, from One light to Four lights, like the level on a tape deck. The money is the voltine: a hundred sparks to one, and nobody files the sparks.',
    'SELECT DISTINCT Region, Subregion FROM countries; goes one drawer deeper.',
]
