"""The regulars: people who turn up in the building without working in it. Pure data, all of it invented.

RECORDS is what the characters cabinet holds (make_records.py files it). ABOUT is the dozen of them who can be met:
a description, something to say, and an autograph for the book. Their portraits are in portraits.py. `where` is a floor of world.PLACES."""

# id, name, known for, hair, height of hair in cm (None: would not hold still), says
RECORDS = [
    (701, "Dazzle Pemberton", "Aerobics", "Headband, with hair above and below", 14, "And five, six, seven, eight."),
    (702, "Chip Cufflink", "Doing deals", "Slicked, reflective", 2, "Have your phone call my phone."),
    (703, "Professor Perm", "Inventions", "Perm", 41, "It worked in the garage."),
    (704, "Kevin Fourthnote", "One song on the keytar", "Mullet", 19, "This next one is also that one."),
    (705, "Madame Synthia", "Reading the future on a pocket calculator", "Turban, solar-powered", None, "I see a seven."),
    (706, "The Masked Accountant", "Wrestling, bookkeeping", "Unknown", None, "It balances or it goes over my knee."),
    (707, "Gloria Cliffhanger", "A television serial", "Swept back, in a wind nobody else feels", 27, "There is something I must tell you."),
    (708, "Walter Rewind", "Second halves of films", "Parted, with tracking lines", 5, "Do not tell me how it starts."),
    (709, "Trixie Highscore", "Arcades", "Side ponytail", 22, "Three initials. That is all anybody needs."),
    (710, "Lance Moustache", "Solving cases that were already closed", "Moustache, mostly", 3, "Just as I suspected afterwards."),
    (711, "Doctor Wobble", "Jelly", "Moulded", 12, "Nobody move."),
    (712, "Brenda Laser", "Laser shows in school halls", "Crimped", 18, "Can we lose the lights?"),
    (713, "Vince Velour", "Tracksuits", "Curls", 9, "Feel that. Go on, feel that."),
    (714, "Dolores Fax", "Sending things by fax that are not paper", "Bun, with a pencil and a spare pencil", 11, "It should be with you by now."),
    (715, "Barry Autocue", "Reading out whatever is put in front of him", "Newsreader", 6, "Good evening, smile, turn to camera two."),
    (716, "Hank Hologram", "Only being visible from the left", "Shimmering", None, "Try standing over there."),
    (717, "Luna Legwarmer", "One leg warmer", "Scrunchie", 16, "The other one is out on hire."),
    (718, "Left Stereo", "Half of a duo", "Flat top", 15, "We finish each other's"),
    (719, "Right Stereo", "The other half", "Flat top", 15, "sandwiches."),
    (720, "The Baron of Blazers", "Going through doors sideways", "Blow-dried", 13, "It is not the padding. It is me."),
    (721, "Roxanne Rollerink", "Not being able to stop", "Feathered", 17, "Mind out."),
    (722, "Montague Montage", "Getting better at things very quickly", "Shorter at the start than at the end", None, "Put some music on."),
    (723, "Penny Slot", "Holiday slides", "Bob", 4, "And this is the same view, a bit later."),
    (724, "T.R.A.Y.", "Being a robot that serves tea near the cup", "Aerial", 30, "TEA IS SERVED. TEA IS ON FLOOR."),
]

ABOUT = {
    "Dazzle Pemberton": {
        "where": "basement", "aka": ["dazzle", "pemberton", "aerobics"],
        "desc": "An aerobics instructor in two leotards, one worn as a precaution. Dazzle Pemberton has been jogging on the spot by "
                "the blackboard for some time, and the spot is beginning to show.",
        "lines": ["GROUP BY floor, and stretch. HAVING count over eight, and hold. Feel that? That is a filter on groups.",
                  "People skip the warm-up, and then they pull something. Usually too many rows.",
                  "I do everything in eights. LIMIT 8. ORDER BY effort DESC. And breathe.",
                  "No, I cannot stand still. I tried in 1981. I do not talk about 1981."],
        "sign": "Dazzle P. (written while jogging, legible in places)"},
    "Walter Rewind": {
        "where": "basement", "aka": ["walter", "rewind"],
        "desc": "The night clerk of a video shop, with an armful of cassettes. Customers return them unrewound, so Walter Rewind has only "
                "ever seen how films end, and has strong views on all of them.",
        "lines": ["ORDER BY released DESC. It is how I see everything. In the last one they all come home, get younger and forget each other.",
                  "I have watched a great many second halves. Somebody always looks out over the sea. I have no idea who.",
                  "Be so good as to end your query with a semicolon. I like to know when a thing is over. It is my best part.",
                  "LAG gives you the previous row. I would give anything for LAG."],
        "sign": "dniweR retlaW"},
    "Kevin Fourthnote": {
        "where": 0, "aka": ["kevin", "fourthnote", "keytar", "musician"],
        "desc": "A musician in a sleeveless jacket, lit from below by nothing you can find. Kevin Fourthnote plays a keytar and has one song. It "
                "has four notes, and Kevin is saving the fourth.",
        "lines": ["This one is called DISTINCT. It is the same as the last one, but you only hear it once.",
                  "I asked for a list of my hits. COUNT said one. COUNT DISTINCT also said one. So that has been checked.",
                  "I would play you the long version. It is the short version, and then I stand here.",
                  "They let me rehearse in the lift. Everybody gets off. I take it as applause."],
        "sign": "KEVIN (the K is a small lightning bolt, and so is everything else)"},
    "Dolores Fax": {
        "where": 0, "aka": ["dolores", "fax"],
        "desc": "A visitor with a fax machine on a strap, feeding it a cheese sandwich a corner at a time. Dolores Fax has never "
                "posted anything, and regards the post room with pity.",
        "lines": ["I faxed over a birthday cake at ten. They say it arrived flat. Well, it was a card by then.",
                  "An INNER JOIN is when both ends are switched on. I have mostly LEFT JOINs.",
                  "I sent them a NULL this morning. They rang to say nothing had come. I said yes.",
                  "The same page four times is not four pages. Ask for DISTINCT before you ring me."],
        "sign": "Dolores Fax (page 1 of 1, please confirm receipt)"},
    "Chip Cufflink": {
        "where": 1, "aka": ["chip", "cufflink", "deal", "phone"],
        "desc": "A deal maker in a shirt with a different collar from the rest of the shirt. Chip Cufflink carries a portable "
                "telephone with a handle, and is followed at a short distance by the battery.",
        "lines": ["I closed four deals before breakfast. I joined them to the lunches and now I have closed twenty-eight.",
                  "Buy one, sell one, SUM the lot, and never ask me what one row stands for.",
                  "I ring myself every hour. It is engaged. That is how you know I am doing well.",
                  "I sold them a bond that never grows up. Four per cent, no end date. It rang last night to ask for money.",
                  "My average deal is enormous. My median deal is a sandwich."],
        "sign": "Chip Cufflink (and a number which is always engaged)"},
    "The Masked Accountant": {
        "where": 1, "aka": ["masked", "accountant", "wrestler", "mask"],
        "desc": "A very large person in a mask, a cape and a pair of reading glasses worn over the mask. The Masked Accountant wrestles on "
                "Fridays and does the books for the arena, and both end in a pin.",
        "lines": ["My finishing move is the Double Entry. You go down on the left and, at the same moment, on the right.",
                  "Somebody summed after the join. I had them counting on the canvas until they found the other half.",
                  "I once held a NULL for eleven minutes. There was nobody there. The referee counted COUNT(*), so I won.",
                  "In the ring I am feared. In the third quarter I am reconciled."],
        "sign": "X (signature checked against X, difference nil)"},
    "Madame Synthia": {
        "where": 2, "aka": ["madame", "synthia", "calculator"],
        "desc": "A fortune teller with a pocket calculator on a small velvet cushion. Madame Synthia reads the future to eight digits, "
                "and by daylight only, because of the battery.",
        "lines": ["I see a window. It is a function. OVER it, somebody has drawn a curtain, by PARTITION.",
                  "LEAD shows the next row. People pay me for that. Do not tell them it is built in.",
                  "The number turns upside down, and it says SHOES. You will wear shoes.",
                  "You will meet a tall dark table. It will have two rows where you wanted one."],
        "sign": "Madame Synthia (she had already signed it)"},
    "Gloria Cliffhanger": {
        "where": 2, "aka": ["gloria", "cliffhanger", "actor", "star"],
        "desc": "The star of a serial that has been running since before the building. Gloria Cliffhanger has left it eleven times, and always turns "
                "to the window before saying anything important. There is no window on that side.",
        "lines": ["I have looked at the row before this one. And what I found there was",
                  "They told me the gap was one year. But the calendar... the calendar had",
                  "I married the same person in three seasons. Use ROW_NUMBER, keep the first, and never, ever ask about",
                  "You think that is the last row? It is ordered by a date kept as text. Which means that the real last row is"],
        "sign": "Gloria Cliffhang (to be continued)"},
    "Lance Moustache": {
        "where": 3, "aka": ["lance", "moustache", "mustache", "detective", "eye"],
        "desc": "A private eye with a loud shirt and a moustache that enters the room first. Lance Moustache only takes on cases that "
                "have been closed, and has never lost one.",
        "lines": ["I knew it was a self-join. I said so the moment I had read the answer.",
                  "Two rows, one name, same address. Either twins or a duplicate. I waited outside until somebody else worked it out.",
                  "Recursion. You follow the manager, then the manager's manager, and you stop at the coffee machine.",
                  "The gap in the record? I noticed it the way you notice a step that is not there. My knee is much better."],
        "sign": "L. Moustache (dusted for prints; they are L. Moustache's)"},
    "Trixie Highscore": {
        "where": 3, "aka": ["trixie", "highscore", "arcade", "champion"],
        "desc": "An arcade champion with a purse full of small change and one very strong thumb. The initials AAA have been "
                "scratched into the lift, the shelves and, at some point, the door you came in by.",
        "lines": ["RANK leaves a gap after a tie. DENSE_RANK does not. I have been thrown out of a pier over this.",
                  "I hold every place in the top ten. ROW_NUMBER, obviously. No ties. AAA.",
                  "Nobody ever asks about the lowest score. ORDER BY score. It is Kevin.",
                  "You get three lives and a semicolon. Spend the semicolon last."],
        "sign": "AAA"},
    "Professor Perm": {
        "where": 4, "aka": ["professor", "perm", "inventor"],
        "desc": "An inventor whose hair is on the blueprints, because the doors had to allow for it. Professor Perm holds "
                "patents on an umbrella for indoor use and on the doorframe it got stuck in.",
        "lines": ["I built a machine that does nothing twice as fast. EXPLAIN says it is a full scan. I say it is thorough.",
                  "An index is a list of where things are. I have one for the garage. It says: garage.",
                  "Every table should do one thing. Mine folds, plays a tune and is a duck.",
                  "They asked for a primary key. I made eleven, in the primary colours."],
        "sign": "Prof. Perm (patent applied for)"},
    "T.R.A.Y.": {
        "where": 4, "aka": ["tray", "t.r.a.y", "robot", "t.r.a.y."],
        "desc": "A robot on three wheels, bought for the canteen in a good year. T.R.A.Y. pours with great accuracy at the place "
                "where the cup was yesterday.",
        "lines": ["TEA IS SERVED. LOCATION OF CUP: NULL. TEA IS SERVED.",
                  "I HAVE A FOREIGN KEY. IT REFERENCES A CUP. THE CUP HAS BEEN DELETED. I HAVE FEELINGS ABOUT CASCADE.",
                  "STAIRS DETECTED. STAIRS DETECTED. PLEASE CARRY ME.",
                  "WHERE SUGAR IN (1, 2) OR SUGAR IS NULL. MOST PEOPLE FORGET THE LAST ONE."],
        "sign": "01010100 (a damp ring)"},
}

# What drifts past at the desk now and then, among the other small sounds. Any floor.
PASSING = [
    "Roxanne Rollerink goes by on eight wheels, says mind out, and is followed by the sound of a cabinet.",
    "The Baron of Blazers comes through the door sideways, one shoulder and then, after a while, the other.",
    "Four notes on a keytar, far away in the lift. No. Three notes.",
    "Barry Autocue reads the fire notice aloud in the corridor, with feeling, including the date of printing.",
    "Hank Hologram has been in the room for an hour. You only notice when you lean to the left.",
    "Doctor Wobble carries a tray past at the speed of a glacier. Something on it is still going when the footsteps have stopped.",
    "The Stereo twins ask the way to the canteen, Left first and Right a moment after.",
    "Brenda Laser asks if anybody minds. The room fills with smoke. A green line crosses it and spells HELO.",
    "Vince Velour brushes past, and for some minutes your sleeve clings to things.",
    "Montague Montage learns to type in the corridor. It takes ninety seconds, and there is music.",
    "Penny Slot has a carousel of eighty slides and is looking for somewhere with a white wall.",
    "Luna Legwarmer is asking at every desk about the other one.",
]
