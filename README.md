<p><img src="docs/art/terminal.svg" width="100%" alt="Typed at a green terminal: SELECT * FROM BASEMENT; The terminal beeps. There is no cabinet by that name. Then: TRAIN. You take the BASEMENT key and go down the stairs. The letters of BASEMENT step down a staircase. A text adventure in SQL, with 58 cases and 232 training drills."></p>

**The title is a query, and it does not run. The basement is a room, not a cabinet.**

This is a text adventure that teaches SQL, in a terminal, on the invented records of an
80s investment house that does not exist. The house has backed bakeries, camera shops, a mullet
museum and a digital sundial, paid for them with loans, shares and at least one napkin, and
written all of it down. It is your first morning: you get a badge, a desk on the ground floor and
a stream of questions, and you answer them in SQL. If you have never written a query, or have
forgotten how, that is what the basement is for.

<p><img src="docs/art/snapshot-1986.jpg" width="100%" alt="A faded flash photograph, slightly crooked and dated 24 12 '86. The worn box of SELECT * FROM BASEMENT leans on a wood-panelled wall beside a beige computer, a keyboard, a mug of coffee, a mixtape and a floppy disk half out of its sleeve. The screen says: insert disk 1 of 1, not that way up, thank you."></p>

*The box, Christmas 1986. There was no box, and the photograph is no more real than the sundial.*

**[Play now, in your browser](https://alegonca.github.io/select-star-from-basement/)** · **[Install it](#-play)** · **[Read the manual](docs/manual.pdf)** · **[Every command](docs/PLAYING.md)**

## `>` PLAY

**[Play it in your browser](https://alegonca.github.io/select-star-from-basement/).** There is nothing to install. The first visit downloads
about 16 MB, and your progress stays in that browser; its **Save** button gives you a copy to take elsewhere.

Or install it, which gives you a terminal of your own and a game that works offline:

**1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).** It is one small
program, and it fetches everything else the game needs.

**2. Get the game.** Use **Code > Download ZIP** at the top of this page and unpack it, or:

```sh
git clone https://github.com/Alegonca/select-star-from-basement
```

**3. Open the folder and start.**

| Your computer | What to do |
|---|---|
| Windows | double-click `play.cmd` |
| macOS, Linux | open a terminal in the folder and type `sh play.sh` |

The first start needs a connection, for uv to fetch Python and the database engine. After that
it works offline.
Stuck at any of these steps? [The manual](docs/manual.pdf) takes them one at a time.

## `>` LOOK

<p><img src="docs/screen-desk.svg" width="100%" alt="The game: LOOK shows the Registry, its filing cabinets and terminal; TALK gets a remark from the Registrar"></p>

## `>` TRAIN

Predict, fill a gap, mend a broken query, open a lock. Star, the assistant who lives in the
terminal, helps when asked. Nothing counts against you down here.

<p><img src="docs/screen-drill.svg" width="100%" alt="A drill asks what a query will return, and Star crosses out one of three answers"></p>

## `>` SUBMIT

Every case has a trap. A wrong answer comes back with a stamp that says what kind of wrong.

<p><img src="docs/screen-stamp.svg" width="100%" alt="The printout returns from the pneumatic tube stamped WRONG: too few columns"></p>

## `>` MAP

There are 58 cases upstairs. Each floor ends in a big one, and closing it opens the lift.

<p><img src="docs/art/building.svg" width="100%" alt="The building in section, drawn with the game's own room sketches. Rooftop, the Drawing Office: keys, redundancy and types. Third floor, the Archive: recursion, pivots, gaps and duplicates. Second floor, the Clock Room: window functions, WITH and dates. First floor, the Analysts' Pool: joins and totals that count things twice. Ground floor, the Registry: your desk, with filtering, grouping and first joins. Basement, the Training Room: 30 lessons and 232 drills, from the first SELECT."></p>

## `>` TALK

Twelve people who do not work here are in the building anyway. They sign autographs, write letters,
turn up at meetings and take the biscuits, and all of it is on file.

<p><img src="docs/art/cast.png" width="100%" alt="Twelve pixel portraits in green and amber: Dazzle Pemberton, aerobics; Walter Rewind, second halves of films; Kevin Fourthnote, one song on the keytar; Dolores Fax, things that are not paper; Chip Cufflink, deals; the Masked Accountant, wrestling and bookkeeping; Madame Synthia, the future, on a calculator; Gloria Cliffhanger, a serial; Lance Moustache, cases already closed; Trixie Highscore, arcades; Professor Perm, inventions; and T.R.A.Y., a robot that serves tea near the cup"></p>

## `>` ATLAS

<p><img src="docs/art/world.svg" width="100%" alt="The world map on the Registry wall, in green pixels: the Neon Strand in the west, the Vector Alps in the north, the Chrome Belt below them, and the islands of the Static Sea in the east"></p>

**Everything filed in this building is invented**: 96 countries in four regions, the firms,
the ventures, the loans, the staff, the letters, the tea and the visitors. The money is the voltine, a
hundred sparks to one. It is always somewhere between 1975 and 1986.

A small program that comes with the game, [make_records.py](make_records.py), made it all up
from a fixed seed. Blanks beside zeros, dates kept as text and lists that disagree were planted
on purpose, because that is where the traps are.

## Small print

This is a personal game for learning SQL. The investment house, its ventures and its firms do not
exist, no real company or country is described here, and nobody has reviewed, sponsored or
endorsed the game. Any likeness to a real one is an accident. Nothing here is investment advice,
least of all the digital sundial.

The game was built with the help of Claude, Anthropic's AI model. It needs no AI to play.

This is the first edition, and it will have mistakes that nobody planted. If you find one, or have an
idea for a venture, [leave a note at the desk](https://github.com/Alegonca/select-star-from-basement/issues/new/choose).

Want to add a case? See [CONTRIBUTING.md](CONTRIBUTING.md). The folder `.gm/` holds the
answers. Nothing stops you opening it, which is the honour system.

## Use it, change it, credit it

You may play, share and adapt this game, or build your own from it, as long as you credit
**Alejandro González-Caro** and do not use it commercially. A line like this, where people will
see it, is enough:

> Based on [SELECT * FROM BASEMENT](https://github.com/Alegonca/select-star-from-basement) by Alejandro González-Caro

The code is under [PolyForm Noncommercial 1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt), and
the words and pictures are under [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt). [LICENSE](LICENSE) says
which is which. The fonts have terms of their own: see [NOTICE](NOTICE). For commercial use, ask first.
