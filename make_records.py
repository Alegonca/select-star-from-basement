"""Make the records: everything the filing cabinets hold, invented from a fixed seed.

    uv run make_records.py

The investment house, its firms, ventures, loans, staff, payments, results and visitors do not exist, and neither
do the countries, their regions or their money, the voltine. No record, name or figure is taken from a
real company, organisation or place, and nothing here is advice about anybody's money. The countries
are listed in records/world.csv.

The same seed always gives the same files, so an answer never goes out of date. The puzzles need
awkward records, so they are planted here on purpose: blanks beside zeros, dates kept as text,
totals that disagree, flags in two styles, tags whose parent is missing.
"""
import csv
import datetime as dt
import json
import random
from pathlib import Path

import regulars

HERE = Path(__file__).parent / "records"
R = random.Random(1986)
DAY = dt.timedelta(days=1)

# ----- words to build names from
FIRM_WORDS = (
    "Almond Almanac Anchor Anvil Arbour Armchair Awning Badger Balcony Barrow Basalt Beacon Bellows Birch Biscuit Bobbin "
    "Bracken Bramble Bridle Bugle Burrow Cabbage Candle Canoe Canopy Carousel Cedar Chimney Cinder Clover Cobalt Comfrey "
    "Copper Corkscrew Cricket Cushion Cypress Daisy Dovetail Dragonfly Dumpling Easel Ember Fanfare Fathom Fennel Fern Ferry "
    "Fiddle Finch Flagstone Flint Foxglove Fulcrum Gable Garnet Gazebo Ginger Girder Granite Gudgeon Hammock Harbour Harp "
    "Hazel Hearth Heron Hinge Hopper Hornbeam Inkwell Ivy Jackdaw Juniper Kazoo Kettle Kite Ladle Lantern Larch Lattice "
    "Lighthouse Lilac Limpet Linnet Lobster Locket Lodestar Lupin Macrame Mallet Macaroon Maple Marble Marigold Marmot Meadow "
    "Millstone Marzipan Moss Muffin Muffler Mustard Needle Nettle Nutmeg Oboe Orchard Footstool Otter Paddle Paperclip Parasol "
    "Parsley Pebble Pancake Pendulum Pepper Petrel Piccolo Pigeon Pillar Plover Plum Poplar Porridge Primrose Pudding "
    "Pumpkin Quarry Quill Quince Raft Radish Reed Ribbon Rivet Robin Rowan Rudder Saffron Sandpiper Satchel Saucer Scallop "
    "Schooner Sextant Skylark Sofa Sorrel Spindle Spruce Stencil Stirrup Stork Sundial Tambourine Teapot Thicket Thimble "
    "Thistledown Trellis Trowel Bassoon Tulip Turnip Unicycle Velvet Vestibule Walnut Wicker Willow Windlass Wren Yarrow Zephyr").split()
FIRM_KIND = {
    "Family": ["{w} Brothers and Sisters", "{w} Family Shop, Est. Recently", "{w} and Aunt", "Uncle {w}'s Novelties and Repairs"],
    "Chain": ["{w} Shops and One Kiosk", "{w} on Every Corner", "{w} Stores and More Stores"],
    "Overseas": ["{w} Overseas and Back", "{w} Import, Mostly", "{w} Import and Occasional Export"],
}
PLACES = ["behind the Cinema", "on the Pier", "at the Bus Station", "in the Shopping Arcade", "by the Car Wash", "on the Ring Road", "under the Flyover",
          "next to the Arcade", "in the Old Town", "above the Laundrette", "opposite the Town Hall", "on Platform Two", "in the Basement", "near the Airport"]
WORKS = {
    "Food": ["Sandwich Bar", "Cheese Counter", "Self-service cheese bar", "All-night Bakery", "Soup Counter", "Pancake House",
             "Luxury Picnic Hire", "Affordable luxury tea room", "Crackers and Cheese Kiosk", "Fondue Set Rentals", "Floating Doughnut Stand"],
    "Leisure": ["Roller Rink", "Luxury Crazy Golf", "Disco Bus", "Video Shop", "Rental Karaoke Machines", "Bowling Alley",
                "Deluxe Waiting Room", "Indoor Beach", "tuxedo rental counter", "Trampoline Hall", "Photo Booth, Deluxe Model,"],
    "Gadgets": ["Calculator Repair Shop", "Disco Lights and Cheese Slicers", "Answering Machine Showroom", "DELUXE cheese graters, sold", "Luxury Doorbells", "Rental Typewriters",
                "Digital Watch Kiosk", "Cordless Phone Shop", "deluxe toaster centre", "Talking Alarm Clocks", "Cheese Thermometer Works", "Second-hand Robot Dealer"],
}
# Written one by one, and shuffled in among the names above. The sensible ones are here so that the others have company.
ONE_OFFS = {
    "Food": [
        "Shoulder of Lamb, Shoulder Pad Included", "Restaurant That Only Serves Garnish", "Soup Vending Machine, Fork Provided", "Family Bakery", "Fondue for One", "Prawn Cocktail Drive-through",
        "Ice Cream Van with an Answering Machine", "Jelly Moulds in the Shape of Other Jelly Moulds", "Neon Porridge", "Airline Food, Without the Airline", "Corner Shop and Post Counter", "Microwave Cookery School, Four-minute Course",
        "Vol-au-vent Insurance", "Breakfast Cereal for Dinner Parties", "The World's Second-longest Buffet", "Fish and Chips by Fax", "Toast Library", "Salad Bar with Bouncer", "School Canteen Trays", "Low-fat Water",
        "Pineapple on Everything", "Cocktail Umbrella Repairs", "Picnic Lift, Six Floors", "Greengrocer", "Quiche of the Month Club", "Trifle Viewing Gallery", "Popcorn Subscription by Post", "Gravy Fountain, Indoor", "Sandwiches Cut into Very Small Triangles", "Lunchbox Valet",
        "Instant Coffee, Slow Service", "Butcher", "Tea Delivered by Remote-control Car", "Ambient Pizza", "Cake Decorated with a Picture of a Better Cake", "Restaurant Entirely on Roller Skates", "Coffee Machine with Self-esteem", "Fruit Bowl Consultants"],
    "Leisure": [
        "Video Shop That Is Always Out of the One You Want", "Mullet Museum and Cafe", "Aerobics in Office Chairs", "Synthesiser Lessons for Pets", "Swimming Pool, Mostly Changing Rooms", "Town Cinema", "Escalator Rides", "Dance Marathon, Seated", "School of Moonlit Saxophone",
        "Leg Warmer Hire by the Leg", "Home Aerobics Studio, Bring Your Own Home", "Hair Salon, Height Restrictions Apply", "Arcade Where Everybody Gets the High Score", "Keyboard Solo Hotline", "Hotel With One Very Good Lamp", "Music Shop", "Slow Motion Running Track",
        "Mirror Ball Polishing School", "Breakdancing for Beginners, Carpeted", "Driving School", "Smoke Machine Fire Drill Service", "Theme Park, Theme to Be Decided", "Mime Radio", "Power Ballad Laundrette", "Holiday Slides Shown by Professionals", "Bookshop", "Quiet Dance Floor Next to a Loud One",
        "Air Guitar Repairs", "Ferry Restaurant", "Jazz Fitness for the Reluctant", "Hot Air Balloon Parking", "Roller Skating Rink, Uphill Only", "Headband Outlet", "Montage Training Centre", "Tennis Club for People Who Like the Outfit", "Hotel Extension", "Bus Tours of the Car Park", "Wedding Band with One Song", "Key Change Academy"],
    "Gadgets": [
        "Shoulder Pad Refinery", "Cassette Rewinding by Post", "Pager That Pages Itself", "Robot Butler with a Fear of Stairs", "Wristwatch with a Smaller Wristwatch", "Television Repairs", "Remote Control for Other Remote Controls", "Portable Telephone, Trolley Included", "Hairspray by the Barrel", "Home Computer for Storing Recipes, One at a Time",
        "Electric Tie Rack, Left-handed", "Office Furniture", "Novelty Telephone in the Shape of a Telephone", "Self-stirring Mug, Spoon Sold Separately", "Fax Machine for the Beach", "Calculator with Opinions", "Beige Paint for Computers", "Camera Shop", "Synthesiser That Only Plays Doors Closing", "Executive Desk Toy Repairs",
        "Car Phone Without the Car", "Tape Head Cleaner Cleaner", "Umbrella for Indoor Use", "Inflatable Filing Cabinet", "Alarm Clock That Apologises", "Bicycle Shop", "Laser Pointer Without the Laser", "Doorbell with a Fade-out", "Clap-operated Hands", "Digital Sundial", "Dot-matrix Greeting Cards, Allow Forty Minutes", "Typewriter with Undo Button, Decorative",
        "Lamp Factory", "Portable Hole Punch, Two Operators", "Exercise Bike That Goes Downhill", "Joystick for Escalators", "Video Recorder Clock Setting Service", "Personal Stereo for Two", "Pocket Calculator, Large Pocket Supplied", "Briefcase That Contains a Smaller Briefcase", "Electric Stapler, Comfort Model"],
}
LATER = {                                                  # a second drawer of one-offs, on ventures the first left plain
    "Leisure": [
        "Beginners' Moonwalking Academy, Exit Only", "Dating Agency by Dot-matrix Printer", "Laser Tag for the Very Polite", "Hotline for People Who Dialled the Wrong Hotline", "Keytar Orchestra, Nobody on Drums",
        "Mixtape Notary", "Self-help Cassette, Side B Disagrees", "Moustache Valet Parking", "Waterbed Showroom, Upstairs from the Piano Shop", "Perm Insurance, Rain Not Covered", "Theatre of the Freeze Frame, Everybody Jumping",
        "Sweatband Museum, Currently Damp", "Slow Clap Training Camp", "Slumber Party for Executives", "Crowd Scene Hire, Both Extras", "Retirement Home for Backing Dancers", "Wind Machine Experience, Hold On to Something",
        "Mullet Barber, Front and Back by Separate Appointment", "Nightclub Lost in Its Own Fog"],
    "Food": [
        "Nouvelle Cuisine, Magnifying Glass Supplied", "Breakfast Bar with a Velvet Rope", "Kiwi Fruit, Explained", "Cocktail Bar, Umbrellas First", "Spaghetti Hoops by the Metre", "Fondue Lifeguard Service", "Microwave Restaurant, Ping Included",
        "Birthday Cake That Somebody Jumps Out Of, Eventually", "Chocolate Fountain Plumbing", "Dessert Trolley, Display Only", "Yogurt with a Fitness Plan", "Executive Lunch, Mostly Briefcase", "Toasted Sandwich Maker Rescue Centre",
        "Milkshake Bar, One Couple at a Time", "Power Breakfast, Generator Included", "Sun-dried Soup", "Popping Candy for the Nervous"],
    "Gadgets": [
        "Home Computer That Prints Please Wait on Real Paper", "Talking Car That Only Discusses Other Cars", "Shoulder Pads, Left and Right Sold to Different Customers", "Sunglasses Shop, Nights Only", "Floppy Disk Ironing Service",
        "Answering Machine That Will Not Take No", "Satellite Dish, Dinner Service for Twelve", "Home Computer with Only the Space Bar", "Portable Television, Handles for Four", "Stopwatch That Cannot"],
}
KEYWORDS = ("cheese", "disco", "rental", "luxury", "deluxe")
STAFF_NAMES = ("Blotter Binder Ledger Crayon Stapler Folder Ribbon Inkwell Pencil Eraser Tab Docket Index Margin Column Footnote Comma Bracket "
               "Asterisk Ampersand Hyphen Tilde Carriage Drawer Hinge Castor Lamp Kettle Saucer Spoon Trolley Clipboard Tray Envelope Stamp Seal "
               "Parcel Twine Gusset Pocket Button Collar Umbrella Galosh Satchel Lanyard Badge Corridor Lintel Skirting Banister Landing Attic "
               "Gutter Chimney Radiator Boiler Fuse Socket Switch Dial Gauge Lever Pulley Ratchet Sprocket Washer Rivet Plumb Trowel Easel").split()


def text_day(d):
    return d.isoformat() if d else None


def text_midnight(d):
    return d.isoformat() + "T00:00:00.000Z" if d else None


def money(lo, hi, step):
    """A sum with a long tail, mostly round."""
    v = lo * (hi / lo) ** (R.random() ** 1.15)
    return float(round(v / step) * step) if R.random() < .65 else round(v, 2)


def day_between(a, b):
    return a + DAY * R.randrange((b - a).days + 1)


# ----- countries
def countries():
    with open(HERE / "world.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    ids = R.sample(range(1, 400), len(rows))
    return [{
        "CountryID": i, "Code2": r["Code2"], "Code3": r["Code3"], "CountryName": r["CountryName"], "Region": r["Region"],
        "Subregion": r["Subregion"], "IncomeGroup": r["IncomeGroup"] or None,
        "Island": int(r["Island"]), "FirstCall": int(r["FirstCall"]),
    } for i, r in zip(ids, rows)]


# ----- firms
def firms(lands, meetings):
    by_name = {c["CountryName"]: c for c in lands}
    homes = [c["CountryName"] for c in lands]
    words = FIRM_WORDS[:]
    R.shuffle(words)
    for w in ("Lantern", "Kite", "Almond", "Harbour"):       # named in the lessons, so settled by hand
        words.remove(w)
    ids = R.sample(range(1, 1500), 158)
    plan = [("Lantern", "Overseas", "Stereonia"), ("Kite", "Family", "Modemia"), ("Almond", "Overseas", "Stereonia"), ("Harbour", "Family", "Pixelhorn"),
            (None, "Chain", "Modemia"), (None, "Family", "Modemia"), (None, "Family", "Pixelhorn"), (None, "Family", "Pixelhorn"), (None, "Chain", "Pixelhorn")]
    while len(plan) < 158:
        kind = R.choices(["Family", "Overseas", "Chain"], [10, 6, 2.6])[0]
        home = R.choice(["Stereonia", "Laserine", "Wireframe", "Chromara", "Neonara", "Playback"]) if kind == "Overseas" and R.random() < .5 else R.choice(homes)
        if home not in ("Modemia", "Pixelhorn"):
            plan.append((None, kind, home))
    out = []
    for i, (word, kind, home) in enumerate(plan):
        word = word or words.pop()
        joined = day_between(dt.date(1975, 1, 20), dt.date(1986, 9, 30))
        late = [m for m, d in meetings if d >= dt.date(1981, 1, 1)]
        out.append({
            "FirmID": ids[i], "LegalName": R.choice(FIRM_KIND[kind]).format(w=word), "ShortName": word.upper() if R.random() < .8 or i < 4 else word,
            "Country": home, "Code2": by_name[home]["Code2"], "IsLocal": int(kind != "Overseas"), "Type": kind,
            "Stage": R.choices(["Active", "Registered", "Terms Agreed", "Under Review"], [60, 28, 5, 7])[0],
            "Reference": R.choice(late) if i % 3 == 0 else None,
            "Size": R.choices(["Medium", "Small", "Large", "Micro", "Medium, Small", "Micro, Small", None], [29, 26, 21, 13, 3, 2, 6])[0],
            "Ownership": R.choices(["Public", "Private"], [3, 1])[0],
            "RiskClass": R.choices(["Fair / Punt 2", "Bold / Punt 1", "Mild / Punt 3", "Fair", "Punt 2", "Mild", "Bold"], [44, 22, 11, 9, 6, 4, 4])[0],
            "RegisteredOn": None if i % 27 == 9 else text_day(joined),
        })
    return out


# ----- meetings
def meeting_list():
    out, d, n = [], dt.date(1975, 10, 16), 51
    out.append((f"M.{n}", d))
    for year in range(1976, 1987):
        for month, day in ((2, 3), (5, 20), (9, 8)) if year not in (1977, 1982) else ((3, 9), (11, 11)):
            n += 2 if n in (56, 68) else 1                 # two numbers nobody ever used
            out.append((f"M.{n}", dt.date(year, month, day) + DAY * R.randrange(9)))
    return out


# ----- tags: a family tree, with some cards missing
TREE = {
    "Things with plugs": {
        "Kitchen gadgets": {"pop-up toasters": {}, "egg gadgets": {"egg timers": {}, "egg slicers": {}}, "fondue sets": {"fondue forks": {}}, "sandwich presses": {}},
        "Hi-fi": {"headphones": {}, "cassette decks": {"rewind buttons": {}, "cassette cases": {}}},
        "Telephones": {"Answerphone": {"beeps": {}, "recorded greetings": {}}, "telephone cords": {}},
        "Robots": {"robot butlers": {}, "small robots": {"robot slippers": {}}},
    },
    "Nights out": {
        "Dancing": {"dance floors": {"mirror ball polish": {}, "smoke machines": {}}, "roller skates": {}, "dance lessons": {}},
        "Cinemas": {"popcorn": {"popcorn butter": {}}, "double bills": {}},
        "Bowling": {"bowling shoes": {"shoe spray": {}, "odd shoes": {}}, "score sheets": {}},
        "Arcades": {"claw machines": {}, "high scores": {}},
    },
    "Food and drink": {
        "Cheese": {"cheese boards": {"cheese labels": {}}, "cheese storage": {}, "Crackers": {"cracker tins": {}}},
        "Sandwiches": {"sandwich counters": {"toothpicks": {}, "paper napkins": {}}, "sandwich boards": {}},
        "Soup": {"soup spoons": {}, "cold soup": {}, "soup machines": {"soup spills": {}}},
        "Puddings": {"jelly": {}, "trifle": {"trifle bowls": {}}},
    },
    "Hair and clothes": {"Shoulder pads": {"shoulder pad storage": {"left pads": {}, "right pads": {}}, "removable pads": {}}, "Hair": {"hairspray": {}, "headbands": {}}, "Neckties": {}},
    "Shops": {"Rentals": {"video rental": {}, "costume rental": {"costume repairs": {}}}, "Kiosks": {"key cutting": {}, "postcards": {}}, "Shop fittings": {"tills": {"till rolls": {}}, "mannequins": {}}},
    "Office life": {"Stationery": {"paper clips": {}, "staplers": {}, "correction fluid": {}}, "Conferences": {"conference biscuits": {}, "name badges": {}}, "Furniture": {"swivel chairs": {}, "filing cabinets": {}}},
    "Money": {"Cash": {"coin trays": {}, "piggy banks": {}}, "Credit": {"shop tabs": {"tab books": {}}, "vouchers": {}}, "Insurance": {"hat insurance": {}, "trampoline insurance": {}}},
    "Places": {"Seaside": {"piers": {}, "beach huts": {}, "promenades": {}}, "Rooftops ": {"rooftop pools": {}, "rooftop golf": {}}, "Basements": {"basement bars": {}, "basement offices": {}}, "High streets": {"shopping arcades": {}, "corner shops": {}, "railway kiosks": {}}},
    "Customers": {"Window shoppers": {}, "Regulars": {}, "Party planners": {"balloon folders": {}}, "Counter staff": {"night shift": {}, "receptionists": {}}},
    "Publicity": {"Leaflets": {"giant leaflets": {}, "tiny leaflets": {}}, "Jingles": {"radio jingles": {}, "lift music": {}}, "Sponsorship": {"sponsored umbrellas": {}, "hairspray": {}}},
}
UNLISTED = {"Hi-fi", "Robots", "Arcades", "Puddings", "Kiosks", "Cash", "High streets", "Counter staff", "Jingles", "Shoulder pads", "Conferences", "Cinemas"}


def tag_tree():
    """[{id, label, parent, listed}] in the order of the tree. The top cards hang from a card nobody has."""
    ids = iter(sorted(R.sample(range(5000, 7000), 400)))
    top = next(ids)
    out = []

    def walk(branch, parent):
        for label, below in branch.items():
            i = next(ids)
            out.append({"TagID": i, "Label": label, "ParentTagID": parent, "listed": label not in UNLISTED})
            walk(below, i)
    walk(TREE, top)
    out.append({"TagID": next(ids), "Label": "miscellaneous", "ParentTagID": None, "listed": True})
    return out


def lineage(tag, by_id):
    while tag:
        yield tag
        tag = by_id.get(tag["ParentTagID"])


# ----- ventures
def pick_lands(lands, regional):
    """The countries of one venture or loan. Business goes where business goes, and to a neighbourhood when there are several."""
    weight = {"One light": 5, "Two lights": 6, "Three lights": 4, "Four lights": .25}
    pool = [c for c in lands if c["CountryName"] not in UNREACHED]
    for c in pool:                                         # some ask often, some hardly ever
        KEEN.setdefault(c["Code3"], R.choice([.4, .7, 1, 1, 1.5, 3, 5]))
    if not regional:
        return R.choices(pool, [weight[c["IncomeGroup"]] * KEEN[c["Code3"]] for c in pool])
    first = R.choices(pool, [weight[c["IncomeGroup"]] * KEEN[c["Code3"]] for c in pool])[0]
    near = [c for c in pool if c["Region"] == first["Region"] and c is not first and weight[c["IncomeGroup"]] >= 2]
    if R.random() < .3:                                    # some reach across the map
        near = [c for c in pool if c is not first and weight[c["IncomeGroup"]] >= 2]
    n = min(len(near), R.choice([1, 1, 2, 2, 3, 3, 4, 5, 6, 6, 7, 8, 9, 11, 13]))
    return sorted([first] + R.sample(near, n), key=lambda c: c["CountryName"])


KEEN = {}
UNREACHED = {"Port Mono", "Blank Cay", "Dial Rock"}
SCALES = {"Micro": (2.1e6, 9.8e6), "Small": (9e6, 5e7), "Medium": (2.4e7, 1.4e8), "Large": (9e7, 4e8)}


def ventures(lands, firm_rows, meetings, tags):
    by_id = {t["TagID"]: t for t in tags}
    listed = [t for t in tags if t["listed"]]
    by_acr = {a["ShortName"]: a for a in firm_rows}
    pool = [a for a in firm_rows[4:] if a["Country"] != "Pixelhorn"][:88]
    heavy = {a["FirmID"]: (14 if i < 3 else 5 if i < 12 else 1) for i, a in enumerate(pool)}
    strangers = [{"FirmID": 1600 + 7 * i, "ShortName": w, "LegalName": f"{w.title()} Trading Company"} for i, w in enumerate(("GANTRY", "PONTOON", "SWITCHBACK"))]
    counts = [8] + [R.choice([7, 9, 11, 12, 13, 15, 16]) for _ in meetings[1:]]
    counts[19] = counts[20] = 3
    counts[11], counts[24], counts[28] = 21, 24, 26
    ids = iter(sorted(R.sample(range(20000, 30000), sum(counts))))
    pr, qt, names, out = 0, 0, {}, []
    kite = {5: 1, 12: 1, 22: 2}                             # meeting position -> ventures, so that its latest day holds two
    lantern_last = 30
    for pos, (label, day) in enumerate(meetings):
        for k in range(counts[pos]):
            trade = R.choices(["Food", "Gadgets", "Leisure"], [38, 28, 34])[0]
            private = R.random() < (.2 if trade == "Food" and day.year not in (1976, 1977, 1980, 1983) else 0 if trade == "Food" else .27)
            scale = R.choices(["Small", "Medium", "Large", "Micro"], [36, 35, 20, 9])[0]
            if private and scale == "Small" and day.year in (1975, 1977, 1980, 1985):
                scale = "Medium"
            if private and scale == "Micro" and day.year in (1975, 1978):
                scale = "Medium"
            if private:
                risk = R.choices(["Punt 2", "Punt 1", "Punt 3", "Fair"], [8, 4, 2, 3])[0]
            else:                                          # the boldest ventures are large, the mildest small
                risk = "Bold" if scale == "Large" and R.random() < .3 else "Mild" if scale in ("Micro", "Small") and R.random() < .6 else "Fair"
            lo, hi = SCALES[scale]
            core = money(lo, hi, 5e6 if scale in ("Medium", "Large") else 5e5)
            if scale == "Large" and R.random() < .3:
                core = R.choice([1e8, 1.5e8, 2e8, 2.5e8])
            if risk == "Punt 1" and day.year in (1975, 1976, 1977, 1985) or risk == "Punt 3" and day.year in (1976, 1977, 1980, 1984) \
                    or risk == "Bold" and day.year in (1977, 1978, 1983):
                risk = "Punt 2" if private else "Fair"
            if kite.get(pos, 0) > k:
                a = by_acr["KITE"]
            elif pos <= lantern_last and k == kite.get(pos, 0) and (pos % 5 < 3 or pos == lantern_last) or pos == lantern_last and k == 1:
                a = by_acr["LANTERN"]
            elif k == 3 and pos in (8, 21, 27):
                a = by_acr["ALMOND"]
            elif R.random() < .045 and pos not in (19, 20):
                a = R.choice(strangers)
            else:
                a = R.choices(pool, [heavy[x["FirmID"]] * (x["Type"] == "Overseas" or pos not in (19, 20)) for x in pool])[0]
            quick = scale in ("Micro", "Small") and R.random() < .38 and day.year > 1977
            if quick:
                qt += 1
            else:
                pr += 1
            ref = f"QV{qt:03d}" if quick else f"LV{pr:03d}"
            reach = pick_lands(lands, R.random() < .26)
            if ref in ("LV014", "LV098"):
                while len(reach) != (2 if ref == "LV014" else 5):
                    reach = pick_lands(lands, True)
            if ref == "LV021":                             # one small venture shared by two islands and nobody else
                reach, core = [c for c in lands if c["CountryName"] in ("Blank Cay", "Dial Rock")], 2_400_000.0
            elif ref == "LV033":
                reach = [c for c in lands if c["CountryName"] == "Bitmar"]
            name = f"{R.choice(WORKS[trade])} {R.choice(PLACES)}"
            names[name] = names.get(name, 0) + 1
            if names[name] > 1:
                name += f", Branch {names[name]}"
            co = 0.0 if R.random() < .1 else round(core * R.choice([.05, .1, .2, .4, .5, .8, 1, 1.2, 1.5, 2, 3, 4.5]) * R.uniform(.8, 1.2), 2)
            regulars = None if R.random() < .27 else 0.0 if R.random() < .12 else R.choice([.3, .4, .45, .48, .49, .5, .5, .5, .51, .52, .55, .6, .7, .8, 1.0])
            regions = sorted({c["Region"] for c in reach})
            if len(regions) > 1 and R.random() < .3:
                regions = regions[:1]
            carried = {}
            if R.random() > .09:
                for t in R.sample(listed, R.randrange(4, 14)):
                    for up in lineage(t, by_id):
                        if up["listed"] and up["Label"] != "Soup":      # a card only the loans cabinet has
                            carried[up["TagID"]] = up
            out.append({
                "VentureID": next(ids), "VentureRef": ref, "VentureName": name, "Ownership": "Private" if private else "Public", "Trade": trade,
                "Meeting": label, "MeetingDate": text_day(day), "Track": "Quick" if quick else "Standard", "Scale": scale, "RiskClass": risk,
                "HouseMoney": core, "TotalMoney": round(core + co, 2), "OutsideMoney": co,
                "StaffExpected": None if R.random() < .18 else R.choice([0, 40, 120, 300, 650, 900, 1500, 4000, 12000]) + R.randrange(30),
                "LastEditedOn": (dt.datetime(1986, 7, 1) + dt.timedelta(seconds=R.randrange(12_000_000), milliseconds=R.randrange(1, 1000))).isoformat(timespec="milliseconds") + "Z",
                "RegularsShare": regulars, "Customers": 0 if R.random() < .04 else round(money(2e3, 9e6, 500)),
                "LeadFirm": a["ShortName"], "FirstCall": any(c["FirstCall"] for c in reach), "Island": any(c["Island"] for c in reach),
                "IsLocal": bool(a.get("IsLocal")), "HasTags": bool(carried),
                "Countries": [{k: c[k] for k in ("CountryID", "CountryName", "Code2", "Code3")} for c in reach],
                "FirmData": [{k: a[k] for k in ("FirmID", "ShortName", "LegalName")}],
                "RegionList": [{"Name": r} for r in regions],
                "Tags": [{k: t[k] for k in ("TagID", "Label", "ParentTagID")} for t in carried.values()],
            })
    shelf = random.Random(1986)
    for trade, special in ONE_OFFS.items():                # never on a name the lessons and cases search for
        plain = [p for p in out if p["Trade"] == trade and not any(w in p["VentureName"].lower() for w in KEYWORDS)]
        for p, name in zip(shelf.sample(plain, min(len(plain), len(special))), special):
            p["VentureName"] = name
    for trade, special in LATER.items():
        taken = {n for names_ in ONE_OFFS.values() for n in names_}
        plain = [p for p in out if p["Trade"] == trade and p["VentureName"] not in taken and p["Meeting"] not in ("M.51", "M.55")      # the manual quotes those two
                 and not any(w in p["VentureName"].lower() for w in KEYWORDS)]
        for p, name in zip(shelf.sample(plain, min(len(plain), len(special))), special):
            p["VentureName"] = name
    for p in [p for p in out if p["Tags"]][40:360:80]:      # the flag says no, the tags say otherwise
        p["HasTags"] = False
    firsts = {}
    for year in (1975, 1978, 1979, 1980, 1981, 1982, 1983, 1984, 1986):      # two unbroken runs, and one gap of two years
        for risk, years in (("Punt 1", range(1978, 1987)), ("Punt 3", (1975, 1978, 1981, 1982))):
            mine = [p for p in out if p["MeetingDate"][:4] == str(year)]
            if year in years and not any(p["RiskClass"] == risk for p in mine):
                p = next(p for p in mine[2:] if p["Ownership"] == "Private" and p["RiskClass"] in ("Punt 2", "Fair") and p["VentureRef"] not in firsts) \
                    if any(p["Ownership"] == "Private" and p["RiskClass"] in ("Punt 2", "Fair") for p in mine[2:]) else mine[2]
                p["RiskClass"], p["Ownership"], firsts[p["VentureRef"]] = risk, "Private", risk
    tally = {}
    for p in out:
        tally[p["LeadFirm"]] = tally.get(p["LeadFirm"], 0) + (p["Ownership"] == "Private")
    if 4 not in tally.values():                            # one firm with exactly four private ventures
        name = min(a for a, n in tally.items() if n == 3)
        spare = next(p for p in out if p["LeadFirm"] == name and p["Ownership"] == "Public" and p["RiskClass"] == "Fair" and p["Trade"] == "Gadgets")
        spare["Ownership"] = "Private"
    podium = [p for p in out if p["Trade"] == "Gadgets" and p["Ownership"] == "Public" and p["Scale"] == "Large"]
    for p, v in zip(podium[2:9:2], (390e6, 350e6, 350e6, 350e6)):            # three level on the second step
        p["HouseMoney"] = v
        p["TotalMoney"] = round(v + p["OutsideMoney"], 2)
    kites = [p for p in out if p["LeadFirm"] == "KITE"]    # its largest venture is not its last reference
    max(kites, key=lambda p: p["VentureRef"])["HouseMoney"] = 5_000_000.0
    min(kites, key=lambda p: p["VentureRef"])["HouseMoney"] = 61_000_000.0
    for p in kites:
        p["TotalMoney"] = round(p["HouseMoney"] + p["OutsideMoney"], 2)
    return out


# ----- starter loans
CODE = {"Neon Strand": ("NEON", "NEON, NE"), "Static Sea": ("STAT", "STAT, ST"), "Chrome Belt": ("CHRM", "CHRM, CH"), "Vector Alps": ("VECT", "VECT, VE")}
LOAN_WORK = ["A new sign {p}", "Paint and shelves {p}", "First month's rent {p}", "Counting the chairs {p}", "A second-hand till {p}",
             "A bigger neon sign {p}", "Stock for the shop {p}", "an awning that opens {p}"]
OPENING_WORK = ["Grand Opening {p}", "Balloons for a grand opening {p}", "GRAND OPENING {p}", "Second Grand Opening {p}", "Ribbon, scissors and one grand opening {p}"]


OWN_TOPICS = ["Opening a shop", "Hiring", "Bookkeeping", "Neon signs", "First customers"]


def loans(lands, firm_rows, tags):
    by_name = {c["CountryName"]: c for c in lands}
    listed = [t for t in tags if t["listed"]]
    by_id = {t["TagID"]: t for t in tags}
    flat = [{"TagID": 1200 + 3 * i, "Label": t["Label"].strip().capitalize() if i % 3 else t["Label"].strip()} for i, t in enumerate(tags) if i % 2 == 0]
    outsiders = [{"FirmID": 2000 + 11 * i, "ShortName": f"{w[:3].upper()}{i}", "LegalName": f"{w} and Partners"} for i, w in enumerate(R.sample(FIRM_WORDS, 70))]
    insiders = firm_rows[4:70]
    batches = {}
    per_year = dict(zip(range(1975, 1986), (34, 62, 55, 81, 74, 58, 93, 47, 71, 66, 88)))
    serials, seq, plan = R.sample(range(14000, 19000), 1200), {}, []
    for year, n in per_year.items():
        plan += sorted(R.choices([dt.date(year, m, 1) + DAY * R.randrange(28) for m in (5, 6, 8, 9, 10, 11, 12, 12, 12) + ((1, 2, 3, 4, 7) if year > 1975 else ())], k=n))
    plan = sorted(plan)[:len(plan)]
    out = []
    six = 0
    for i, day in enumerate(plan):
        serial = serials.pop()
        regional = R.random() < .055 and day.year not in (1976, 1980)
        reach = pick_lands(lands, regional)
        amount = R.choice([100000., 150000., 250000., 300000., 300000., 500000., 1000000.]) if R.random() < .3 else money(30000, 2.8e6, 1000)
        if day.year == 1975 and day.month >= 5 and six < 6:
            six, day, amount, regional = six + 1, dt.date(1975, 5, 14), 44000.0, False
            reach = pick_lands(lands, False)
        asked = round(amount * R.choice([1, 1, 1, 1.05, 1.2, .95]), 2)
        opening = R.random() < .17
        lead = R.choices(insiders + outsiders + [None], [24, 18, 13, 9, 7] + [2] * (len(insiders) - 5) + [1.4] * len(outsiders) + [20])[0]
        iso = reach[0]["Code3"] if not regional else "MULTI"
        seq[iso] = seq.get(iso, 0) + 1
        status = R.choices(["Repaid", "Paying Out", "Cancelled", "Being Signed", "Signed"], [42, 36, 8, 9, 5])[0]
        if status == "Being Signed" and day.year in (1978, 1981):
            status = "Repaid"
        sent = day - DAY * R.choice([12, 30, 45, 60, 75, 90, 110, 140, 200, 320])
        if i % 71 == 5:
            sent = day + DAY * R.randrange(2, 40)          # the two dates do not always come in the usual order
        signed = None if status == "Being Signed" or R.random() < .07 else day + DAY * R.choice([-400, -220, -90, -30, 5, 15, 30, 45, 60, 100])
        start = None if status == "Being Signed" or R.random() < .035 else day + DAY * R.choice([3, 8, 12, 18, 25, 30, 40, 60, 120, 260, 420])
        if signed and start and start < signed and i % 9:
            start = signed + DAY * 3
        months = R.choice([6, 12, 12, 18, 18, 24, 24, 30, 36, 48])
        batch = None if R.random() < .35 else (day.year - 1975) * 40 + day.month * 3 + R.randrange(3)
        if batch is not None and batch not in batches:
            batches[batch] = day - DAY * R.randrange(1, 25)
        batch_day = None if R.random() < .02 else batches.get(batch, day - DAY * 9)
        region = reach[0]["Region"]
        carried = {}
        if R.random() < .7:
            for t in R.sample(listed, R.randrange(1, 5)):
                for up in list(lineage(t, by_id))[:R.choice([1, 2, 2])]:
                    if up["listed"]:
                        carried[up["TagID"]] = up
        if R.random() < .12:                               # some topics belong to loans alone
            n = R.randrange(len(OWN_TOPICS))
            carried[7100 + n] = {"TagID": 7100 + n, "Label": OWN_TOPICS[n], "ParentTagID": 7099}
        name = lead["LegalName"] if lead else None
        if lead and i % 97 == 3:
            name = name.replace(" and ", " & ")            # the same partner, spelt another way
        out.append({
            "LoanID": f"{day:%y%m}-{serial}", "AgreementRef": f"{iso}-SL-{seq[iso]:03d}", "Island": any(c["Island"] for c in reach), "FirstCall": any(c["FirstCall"] for c in reach),
            "Region": region, "RegionCode": CODE[region][1 if R.random() < .02 else 0], "Type": "Shared" if regional else "Single",
            "LoanTitle": R.choice(OPENING_WORK if opening else LOAN_WORK).format(p=R.choice(PLACES)), "Status": status,
            "Introducer": R.choice(["A cousin", "The bank next door", "Somebody in the lift", "A friend of the Registrar", "--"]),
            "PartnerName": name, "PartnerID": lead and lead["FirmID"], "FirmID": lead and lead["FirmID"], "PartnerShortName": lead and lead["ShortName"],
            "SentOn": text_midnight(sent), "ApprovedOn": text_midnight(day), "AmountAsked": asked, "AmountLent": amount,
            "AmountPaid": None if status in ("Being Signed", "Signed") else amount if status == "Repaid" else round(amount * R.choice([0, .2, .4, .5, .75, .9]), 2),
            "MonthsAsked": None if R.random() < .09 else months, "BatchNumber": batch, "BatchDate": text_midnight(batch_day),
            "MonthsGiven": None if R.random() < .04 else months + R.choice([0, 0, 0, 6, 12, -3]),
            "AgreementType": None if R.random() < .055 else R.choices(["Standard Contract", "House Contract", "Letter of Agreement"], [54, 43, 3])[0],
            "SignedOn": text_midnight(signed), "StartedOn": text_midnight(start),
            "Activity": None if R.random() < .3 else "Grand Opening" if opening else R.choice(["Shop Fitting", "Opening Stock", "Publicity"]),
            "IsShared": regional, "FileLink": f"drawer/{day.year}/{serial}", "IsOpening": opening, "ReportReceived": status == "Repaid" and R.random() < .55,
            "Countries": ",".join(c["CountryName"] for c in reach), "HasTags": bool(carried),
            "Country": [{k: c[k] for k in ("CountryID", "CountryName", "Code2", "Code3")} for c in reach],
            "Tags": R.sample(flat, R.randrange(8, 24)) if R.random() < .23 else [],
            "Topics": [{k: t[k] for k in ("TagID", "Label", "ParentTagID")} for t in carried.values()],
        })
    # settled by hand: one row the lessons quote, and the odd ones the puzzles need
    three = out[700]
    reach = [by_name[n] for n in ("Fadelia", "Reverba", "Tuner Bay")]
    three.update({"LoanID": "8303-15208", "Type": "Shared", "IsShared": True, "Region": "Static Sea", "RegionCode": "STAT", "Countries": "Fadelia,Reverba,Tuner Bay", "Island": True, "FirstCall": True,
                  "AgreementRef": "MULTI-SL-900", "Country": [{k: c[k] for k in ("CountryID", "CountryName", "Code2", "Code3")} for c in reach]})
    out[333].update({"LoanID": "7906-15377", "Region": None, "RegionCode": "STAT, ST", "Countries": "", "Country": [], "Island": False, "FirstCall": False, "SentOn": None})
    late = [g for g in out if "1975-10" < g["ApprovedOn"] < "1975-13"][:2]    # numbers were not always given out in order of day
    for g, day, serial in zip(late, ("05", "19"), (18999, 14001)):
        g.update({"LoanID": f"7508-{serial}", "FileLink": f"drawer/1975/{serial}", "ApprovedOn": f"1975-08-{day}T00:00:00.000Z", "SentOn": "1975-06-02T00:00:00.000Z"})
    out[120]["AgreementRef"] = out[640]["AgreementRef"] = None
    for a, b in ((210, 211), (402, 405), (555, 551), (90, 95)):
        out[b]["AgreementRef"] = out[a]["AgreementRef"]
    out[211].update({"ApprovedOn": out[210]["ApprovedOn"]})
    out[405].update({"SentOn": out[402]["SentOn"], "LoanTitle": out[402]["LoanTitle"]})
    out[15]["FileLink"] = out[16]["FileLink"]
    slow = next(g for g in out[500:] if g["StartedOn"] and g["SignedOn"])
    slow["StartedOn"] = text_midnight(dt.date.fromisoformat(slow["StartedOn"][:10]) + 40 * DAY)
    codes = {}
    for g in out:
        codes.setdefault((g["AgreementRef"] or "-").split("-")[0], []).append(g)
    big = sorted((c for c in codes if len(codes[c]) >= 14 and c != "MULTI"), key=lambda c: len(codes[c]))
    for g in codes[big[0]][12:] + codes[big[-1]][:1] + codes[big[1]][:len(codes[big[1]]) - 9]:      # an older style of reference
        g["AgreementRef"] = g["AgreementRef"].replace("-SL-", "-LT-")
    for g in [g for g in out if g["Topics"]][30:600:52]:
        g["HasTags"] = False
    top = sorted((g for g in out if g["Region"] == "Static Sea"), key=lambda g: -g["AmountLent"])
    for g in top[:3]:
        g["AmountLent"] = g["AmountAsked"] = 3_000_000.0
    alps = sorted((g for g in out if g["Region"] == "Vector Alps"), key=lambda g: -g["AmountLent"])
    for g, v in zip(alps, (2_900_000.0, 2_500_000.0, 2_500_000.0, 2_100_000.0)):
        g["AmountLent"] = g["AmountAsked"] = v
    return out


# ----- the published totals, which mostly agree with the lists
def published(lands, firm_rows, venture_rows, loan_rows):
    for c in lands:
        mine = [p for p in venture_rows if any(x["CountryID"] == c["CountryID"] for x in p["Countries"])]
        got = [g for g in loan_rows if any(x["CountryID"] == c["CountryID"] for x in g["Country"])]
        c["StarterLoans"], c["Approved"] = len(got), len(mine)
        c["StarterLoanTotal"] = round(sum(g["AmountLent"] / len(g["Country"]) for g in got), 2)
        for k in ("HouseMoney", "OutsideMoney", "TotalMoney"):
            c[k] = float(round(sum(p[k] / len(p["Countries"]) for p in mine)))
    for c in lands[20:190:45]:
        c["StarterLoans"] += 1
    alps = sorted((c for c in lands if c["Region"] == "Vector Alps"), key=lambda c: (-c["StarterLoans"], c["CountryName"]))
    alps[1]["StarterLoans"] = alps[0]["StarterLoans"]                  # two level at the top
    alps[3]["StarterLoans"] = alps[2]["StarterLoans"]                  # two level on the third step
    for i, a in enumerate(firm_rows):
        mine = [p for p in venture_rows if p["FirmData"][0]["FirmID"] == a["FirmID"]]
        a["Approved"] = len(mine)
        a["HouseMoney"], a["OutsideMoney"] = round(sum(p["HouseMoney"] for p in mine), 2), round(sum(p["OutsideMoney"] for p in mine), 2)
        if mine and i % 8 == 5:                            # counted on another day
            a["Approved"] += R.choice([-1, 1]) if len(mine) > 1 else 1
            a["HouseMoney"] = round(a["HouseMoney"] * R.choice([.8, .9, 1.1, 1.25]), 2)
        a["TotalMoney"] = round(a["HouseMoney"] + a["OutsideMoney"], 2)


# ----- the new cabinets: staff, payments, results
FLOORS = [("Registry", ["Registry Clerk", "Records Officer"]), ("Analysts' Pool", ["Analyst", "Ledger Officer"]), ("Clock Room", ["Calendar Officer", "Scheduler"]),
          ("Archive", ["Archive Assistant", "Indexer"]), ("Drawing Office", ["Draughtsperson", "Model Maker"])]


def staff():
    names = STAFF_NAMES[:]
    R.shuffle(names)
    out = []

    def add(title, floor, grade, boss, count=1):
        for _ in range(count):
            start = day_between(dt.date(1951, 3, 1), dt.date(1985, 12, 1))
            left = day_between(start + 200 * DAY, dt.date(1986, 10, 1)) if grade < 6 and R.random() < .2 and start < dt.date(1985, 1, 1) else None
            out.append({"StaffID": 100 + len(out), "Name": f"{R.choice('ABCDEFGHIJKLMNOPRSTUVW')}. {names.pop()}", "JobTitle": title, "Floor": floor, "Grade": grade,
                        "ManagerID": boss, "StartedOn": text_day(start), "LeftOn": text_day(left), "Salary": float(9000 + 4100 * grade + 100 * R.randrange(-12, 13))})
        return out[-1]["StaffID"]
    chief = add("Head of the Building", None, 9, None)
    for floor, titles in FLOORS:
        head = add(f"Head of the {floor}", floor, 7, chief)
        for title in titles:
            lead = add(f"Senior {title}", floor, 5, head)
            add(title, floor, R.choice([2, 3]), lead, R.randrange(3, 7))
    return out


def payments(venture_rows):
    out = []
    for p in venture_rows:
        due = dt.date.fromisoformat(p["MeetingDate"]) + DAY * R.randrange(60, 240)
        n = R.choice([1, 2, 3, 4, 4, 5, 6])
        for i in range(n):
            paid = due + DAY * R.choice([-6, -4, -2, 0, 0, 0, 0, 0, 1, 3, 20])
            closed = due <= dt.date(1986, 10, 31) and R.random() > .04
            out.append({"PaymentID": 70000 + len(out), "VentureID": p["VentureID"], "Instalment": i + 1, "DueOn": text_day(due),
                        "PaidOn": text_day(paid) if closed else None, "Amount": round(p["HouseMoney"] / n, 2)})
            due += DAY * R.choice([182, 365, 365])
    return out


MEASURES = [("cups of tea sold", 200, 90000), ("grand openings held", 1, 40), ("umbrellas lent", 50, 9000), ("apologies posted", 10, 1200), ("metres of ribbon cut", 2, 400)]


def results(venture_rows):
    out = []
    for p in venture_rows:
        first = int(p["MeetingDate"][:4]) + 1
        if first > 1986 or R.random() < .25:
            continue
        for name, lo, hi in R.sample(MEASURES, R.choice([1, 2, 2, 3])):
            target, done = round(money(lo, hi, 1)), 0.0
            for year in range(first, min(first + R.randrange(1, 5), 1987)):
                done = min(done + R.uniform(.05, .5), 1.3)
                out.append({"ResultID": 90000 + len(out), "VentureID": p["VentureID"], "Year": year, "Measure": name, "Target": target,
                            "Reached": None if R.random() < .08 else round(target * done)})
    return out


# ----- the cabinets that tie the others together: who met, who voted, who went to look, who wrote in
WAYS_IN = ["Through the door", "Through the door", "Sideways", "On roller skates", "In the lift, playing", "Out of a cake", "Backwards", "Before anybody else", "Through a cloud of smoke", "By fax"]
CUPS = ["Boardroom", "Boardroom", "Small Room", "Canteen", "The Lift"]
REMARKS = ["Nobody in. The door plays a tune.", "Very good. I bought two.", "Smaller than in the brochure.", "They have painted it beige again.",
           "The queue was mostly me.", "Excellent. My hair will not be the same.", "The manager was in the other branch, looking for me.", "Works, if you stand still.",
           "I was given a badge and asked to help.", "Louder than expected.", "I do not understand it and I would like one.", "The sign is on. So is the other sign."]
CLAIMS = [("Taxi", 4, 60), ("Hairspray", 2, 9), ("Sandwiches", 2, 14), ("Coins for the phone box", 1, 6), ("Cassettes for the journey", 3, 18), ("Shoulder pads, replacement", 6, 30),
          ("Umbrella, lost", 7, 25), ("Leg warmers", 4, 16), ("Film for the camera", 3, 12)]


def on_staff(people, day):
    """Whoever works in the building on that day, the head of it aside."""
    d = text_day(day)
    return [s for s in people if s["Floor"] and s["StartedOn"] <= d and (s["LeftOn"] is None or s["LeftOn"] > d)]


def meetings_held(meetings, people, rnd):
    """Every meeting, with the two at which nothing was approved."""
    held = sorted(meetings + [("M.57", dt.date(1977, 12, 5)), ("M.69", dt.date(1981, 7, 2))], key=lambda m: m[1])
    out = []
    for label, day in held:
        chair = rnd.choice([s for s in on_staff(people, day) if s["Grade"] >= 5])
        out.append({"Meeting": label, "HeldOn": text_day(day), "Room": rnd.choice(CUPS), "ChairID": chair["StaffID"], "CupsServed": rnd.randrange(38, 260),
                    "BiscuitsLeft": 0 if rnd.random() < .7 else rnd.randrange(1, 9), "Adjourned": "Nothing on the agenda" if label in ("M.57", "M.69") else None})
    return out


def tea_prices(rnd):
    """What the canteen charges for a cup, from the day it says so until the next change. In sparks: the canteen does file them."""
    days = ["1975-01-01", "1976-06-01", "1977-11-20", "1979-03-05", "1980-07-14", "1981-04-01", "1982-12-01", "1984-05-28", "1985-06-10", "1986-07-01"]
    price, out = 12, []
    for d in days:
        out.append({"PricedFrom": d, "SparksPerCup": price})
        price += rnd.choice([3, 4, 5, 6])
    return rnd.sample(out, len(out))


# id, name, kind, rate in percent a year (None: nobody asked), years (None: no end), the day it holds on, repaid in, what one of those is worth, small print
MECHANISMS = [
    (901, "Plain Loan", "Lending", 7.0, 6, None, "Voltines", 1.0, "You know how this one goes."),
    (902, "Bond That Matures", "Lending", 5.5, 8, None, "Voltines", 1.0, "It has started wearing a tie."),
    (903, "Bond That Never Grows Up", "Lending", 4.0, None, None, "Voltines", 1.0, "Still lives at home."),
    (904, "Loan Repaid in Fondue", "Lending", 6.0, 4, None, "Pots of fondue", 40.0, "Bring your own long fork."),
    (905, "IOU on a Napkin", "Lending", 0.0, 2, None, "Voltines", 1.0, "The other half of the sum is on the tablecloth."),
    (906, "Handshake, Unsecured", "Lending", None, 3, None, "Voltines", 1.0, "Firm. Slightly damp."),
    (907, "Loan Repaid in Small Change", "Lending", 5.0, 4, None, "Sparks", 0.01, "Please bring a wheelbarrow."),
    (908, "Loan with a Drum Solo in the Middle", "Lending", 8.0, 5, None, "Voltines", 1.0, "Everybody stops while it lasts."),
    (909, "Mixtape Bond, Side A", "Lending", 3.0, 3, None, "Mixtapes", 3.5, "Interest is on Side B."),
    (910, "Swap for Toasters", "Lending", 0.0, 4, None, "Toasters", 25.0, "Two slots each. No exceptions."),
    (911, "Loan Repaid in Applause", "Lending", 10.0, 1, None, "Minutes of applause", None, "Nobody has ever agreed what a minute is worth."),
    (912, "Convertible Loan, Roof Down", "Lending", 6.5, 5, None, "Voltines", 1.0, "Do not sign in the rain."),
    (913, "Ordinary Shares", "Owning", None, None, None, "Voltines", 1.0, "One share, one opinion."),
    (914, "Shares in the Left Half of the Business", "Owning", None, None, None, "Voltines", 1.0, "The till is on the right."),
    (915, "Preference Shares, Preference Unknown", "Owning", None, None, None, "Voltines", 1.0, "We did ask."),
    (916, "Seat at the Table, Table Extra", "Owning", None, None, None, "Voltines", 1.0, "It is a folding seat."),
    (917, "Shares on Approval, Returnable", "Owning", None, None, None, "Voltines", 1.0, "Keep the label on."),
    (918, "Plain Guarantee", "Promising", None, 5, None, None, None, "If it all goes wrong, we pay. We would rather not."),
    (919, "Guarantee, Tuesdays Only", "Promising", None, 2, "Tuesday", None, None, "Things may go wrong on Tuesdays, between nine and five."),
    (920, "Promise with Fingers Crossed", "Promising", None, 1, "Friday", None, None, "Both hands."),
    (921, "Blank Cheque, Very Small Writing", "Promising", None, 1, None, None, None, "Bring a magnifying glass."),
    (922, "Gift, Strings Attached", "Giving", None, None, None, None, None, "Nine metres of them."),
    (923, "Gift, Strings Sold Separately", "Giving", None, None, None, None, None, "See the catalogue, under S."),
    (924, "First Prize, No Competition", "Giving", None, None, None, None, None, "Congratulations."),
]
COMMON = {901: 30, 902: 16, 903: 9, 904: 13, 905: 14, 906: 15, 907: 7, 908: 8, 909: 10, 910: 9, 911: 9, 912: 10, 913: 24, 914: 15, 915: 9, 916: 8, 922: 13, 923: 9}
COVER = {918: 6, 919: 7, 920: 4}                          # 917, 921 and 924 are in the catalogue and have never been asked for


def mechanisms():
    """The ways the house can pay for a venture, sensible and otherwise."""
    return [dict(zip(("MechanismID", "Name", "Kind", "Rate", "Years", "HoldsOn", "RepaidIn", "WorthEach", "SmallPrint"), m)) for m in MECHANISMS]


def years_on(day, n):
    return day.replace(year=day.year + n, day=min(day.day, 28))


def deals(venture_rows, rnd):
    """Which ways paid for which venture. A promise hands nothing over, and a renewal is the old money under a new name."""
    kind, years = {m[0]: m[2] for m in MECHANISMS}, {m[0]: m[4] for m in MECHANISMS}
    lending = [m for m in COMMON if kind[m] == "Lending"]
    ids, out, last = iter(range(40000, 60000)), [], dt.date(1986, 11, 28)

    def sign(v, way, amount, day, renews=None):
        out.append({"DealID": next(ids), "VentureID": v["VentureID"], "MechanismID": way, "Amount": round(amount, 2), "SignedOn": text_day(day),
                    "DueOn": text_day(years_on(day, years[way])) if years[way] else None, "RenewsID": renews})
        return out[-1]
    for v in venture_rows:
        if v["VentureRef"] in ("LV033", "LV120", "QV011") or rnd.random() < .012:
            continue                                       # agreed out loud
        met, money = dt.date.fromisoformat(v["MeetingDate"]), v["HouseMoney"]
        n = rnd.choices([1, 2, 3], [60, 29, 11])[0]
        ways = [rnd.choices(list(COMMON), list(COMMON.values()))[0] for _ in range(n)]
        parts = [rnd.randrange(2, 9) for _ in ways]
        amounts = [round(money * p / sum(parts), 2) for p in parts[:-1]]
        amounts.append(round(money - sum(amounts), 2))
        if rnd.random() < .035:                            # a form that never came back from the printer
            amounts[-1] = round(amounts[-1] * rnd.choice([.5, .75, .9, 1.2]), 2)
        for way, amount in zip(ways, amounts):
            day = min(met + dt.timedelta(days=rnd.randrange(3, 95)), last)
            deal = sign(v, way, amount, day)
            while kind[deal["MechanismID"]] == "Lending" and deal["DueOn"] and dt.date.fromisoformat(deal["DueOn"]) < last and rnd.random() < .42:
                way = rnd.choice(lending) if rnd.random() < .86 else rnd.choice([913, 914, 922])
                deal = sign(v, way, amount, dt.date.fromisoformat(deal["DueOn"]), deal["DealID"])
        if rnd.random() < .2:
            sign(v, rnd.choices(list(COVER), list(COVER.values()))[0], round(money * rnd.choice([.1, .2, .25, .5, .8]), -3), min(met + dt.timedelta(days=rnd.randrange(3, 95)), last))
    return rnd.sample(out, len(out))


def repayments(deal_rows, rnd):
    """What came back, counted in whatever the deal said it would come back in."""
    by, renewed = {m[0]: m for m in MECHANISMS}, {d["RenewsID"] for d in deal_rows}
    out, last = [], dt.date(1986, 12, 12)
    for d in sorted(deal_rows, key=lambda d: d["DealID"]):
        _, _, kind, rate, years, _, unit, worth, _ = by[d["MechanismID"]]
        if unit is None or (kind == "Owning" and rnd.random() < .6) or rnd.random() < .06:
            continue
        signed = dt.date.fromisoformat(d["SignedOn"])
        span, owed = years or 8, d["Amount"] * (1 + (rate or 0) / 100 * (years or 8)) * (.25 if kind == "Owning" else 1)
        share = rnd.choice([.1, .25, .4, .5]) if d["DealID"] in renewed else rnd.choice([.6, .8, .9, 1, 1, 1, 1, 1.05])
        for k in range(1, span + 1):
            day = years_on(signed, k) + dt.timedelta(days=rnd.randrange(-25, 20))
            if day > last:
                break
            if rnd.random() < .07:
                continue                                   # forgot
            value = owed * share / span * rnd.choice([.9, 1, 1, 1, 1.1])
            many = rnd.randrange(3, 90) if worth is None else round(value / worth, 2 if unit == "Voltines" else None)
            out.append({"RepaymentID": 100000 + len(out), "DealID": d["DealID"], "PaidOn": text_day(day), "Quantity": many})
    return out


def votes(venture_rows, meetings, people, rnd):
    """How the table voted on each venture that got through. Some who had left came back for a meeting."""
    taste = {s["StaffID"]: {t: rnd.uniform(.5, .97) for t in WORKS} for s in people}
    regulars = [s for s in people if s["Floor"] and (s["Grade"] >= 5 or s["StaffID"] % 4 == 1)]
    out = []
    for label, day in meetings:
        there = [s for s in on_staff(regulars, day)]
        table = rnd.sample(there, min(len(there), rnd.choice([7, 8, 9])))
        gone = [s for s in people if s["Floor"] and s["LeftOn"] and s["LeftOn"] < text_day(day)]
        if gone and rnd.random() < .45:
            table.append(rnd.choice(gone))
        for p in (p for p in venture_rows if p["Meeting"] == label):
            cast = [[s["StaffID"], "Out for tea" if rnd.random() < .09 else "For" if rnd.random() < taste[s["StaffID"]][p["Trade"]] else "Against"] for s in table]
            while sum(v == "For" for _, v in cast) <= sum(v == "Against" for _, v in cast):       # it got through, so more were for it
                rnd.choice([c for c in cast if c[1] != "For"])[1] = "For"
            for who, vote in cast:
                out.append({"VoteID": 50000 + len(out), "VentureID": p["VentureID"], "StaffID": who, "Vote": vote})
    return out


def visits(venture_rows, people, rnd):
    """Somebody goes to look, usually after the meeting and now and then before it."""
    last, out = dt.date(1986, 12, 1), []
    for p in venture_rows:
        met = dt.date.fromisoformat(p["MeetingDate"])
        places = [c["CountryID"] for c in p["Countries"]]
        tour = rnd.sample(places, len(places)) if rnd.random() < .3 else []            # now and then somebody sees every branch
        n = len(tour) + rnd.choice([0, 0, 1, 1, 2, 3, 4])
        for i in range(n):
            day = met - DAY * rnd.randrange(5, 200) if i >= len(tour) and rnd.random() < .2 else met + DAY * rnd.randrange(20, 1100)
            staff_then = on_staff(people, day)
            if day > last or not staff_then:
                continue
            out.append({"VentureID": p["VentureID"], "CountryID": tour[i] if i < len(tour) else rnd.choice(places), "VisitorID": rnd.choice(staff_then)["StaffID"], "VisitedOn": text_day(day),
                        "Score": None if rnd.random() < .16 else rnd.choice([0, 0, 1, 2, 3, 4, 5, 5, 6, 6, 7, 7, 7, 8, 8, 9, 10]), "Remark": rnd.choice(REMARKS)})
    out.sort(key=lambda v: (v["VisitedOn"], v["VentureID"]))
    return [{"VisitID": 30000 + i, **v} for i, v in enumerate(out)]


def expenses(visit_rows, people, rnd):
    """Claims for a visit, claims for nothing in particular, and a few for visits nobody wrote down."""
    out = []

    def claim(who, visit, day):
        item, lo, hi = rnd.choice(CLAIMS)
        out.append({"ClaimID": 80000 + len(out), "StaffID": who, "VisitID": visit, "ClaimedOn": text_day(day), "Item": item, "Amount": round(rnd.uniform(lo, hi), 2)})
    for v in visit_rows:
        for _ in range(rnd.choice([0, 0, 1, 1, 2, 3])):
            claim(v["VisitorID"], v["VisitID"], dt.date.fromisoformat(v["VisitedOn"]) + DAY * rnd.randrange(1, 40))
    for _ in range(170):
        day = dt.date(1975, 6, 1) + DAY * rnd.randrange(4180)
        claim(rnd.choice(on_staff(people, day))["StaffID"], None, day)
    for c in rnd.sample(out, 9):
        if c["VisitID"]:
            c["VisitID"] = 39000 + c["VisitID"] % 1000
    return sorted(out, key=lambda c: c["ClaimID"])


def letters(venture_rows, people, rnd):
    """What customers write in about. Some do not say which venture they mean, and a few mean one the house never backed."""
    out = []
    for _ in range(960):
        p = rnd.choice(venture_rows)
        day = min(dt.date.fromisoformat(p["MeetingDate"]) + DAY * rnd.randrange(30, 1500), dt.date(1986, 12, 18) - DAY * rnd.randrange(60))
        kind = rnd.choices(["Praise", "Complaint", "Question", "Lost umbrella"], [30, 26, 28, 16])[0]
        reply = day + DAY * rnd.randrange(1, 120)
        done = rnd.random() < .72 and reply <= dt.date(1986, 12, 20)
        about = None if rnd.random() < .08 else 31000 + rnd.randrange(400) if rnd.random() < .025 else p["VentureID"]
        out.append({"VentureID": about, "CountryID": rnd.choice(p["Countries"])["CountryID"], "WrittenOn": text_day(day), "Kind": kind,
                    "AnsweredOn": text_day(reply) if done else None, "AnsweredBy": rnd.choice(on_staff(people, reply))["StaffID"] if done else None})
    out.sort(key=lambda x: x["WrittenOn"])
    return [{"LetterID": 60000 + i, **x} for i, x in enumerate(out)]


def characters(venture_rows, lands, rnd):
    """The regulars, each with a home and most with a venture they will not hear a word against."""
    homes = rnd.sample(lands, len(regulars.RECORDS))
    return [{"CharacterID": i, "Name": name, "KnownFor": known, "Hair": hair, "HairHeight": cm, "Saying": says, "HomeID": home["CountryID"],
             "FavouriteID": None if rnd.random() < .2 else rnd.choice(venture_rows)["VentureID"]}
            for (i, name, known, hair, cm, says), home in zip(regulars.RECORDS, homes)]


def guests(meeting_rows, cast, rnd):
    """Who else was in the room. Few of them had been asked."""
    out = []
    for m in meeting_rows:
        for c in rnd.sample([c for c in cast if c["CharacterID"] not in (716, 723)], rnd.choice([2, 3, 4, 5, 6])):
            out.append({"Meeting": m["Meeting"], "CharacterID": c["CharacterID"], "Invited": int(rnd.random() < .3), "CameIn": rnd.choice(WAYS_IN),
                        "BiscuitsTaken": rnd.choice([0, 1, 1, 2, 2, 3, 4, 5, 7, 12])})
    return out


def signed(letter_rows, venture_rows, cast, rnd):
    """Puts the regulars' names under some of the letters. Each writes mostly about one trade; most letters are from nobody in particular."""
    trade = {p["VentureID"]: p["Trade"] for p in venture_rows}
    writers = [c["CharacterID"] for c in cast if c["CharacterID"] not in (706, 716)]
    likes = {w: rnd.choice(sorted(WORKS)) for w in writers}
    out = []
    for x in letter_rows:
        fans = [w for w in writers if likes[w] == trade.get(x["VentureID"])]
        writer = None if rnd.random() < .55 else rnd.choice(fans if fans and rnd.random() < .35 else writers)
        out.append({**x, "WriterID": writer})
    return out


def main():
    lands, meetings, tags = countries(), meeting_list(), tag_tree()
    firm_rows = firms(lands, meetings)
    R.seed(1987)                                           # each cabinet has its own seed: a change to one leaves the rest alone
    venture_rows = ventures(lands, firm_rows, meetings, tags)
    R.seed(1988)
    loan_rows = loans(lands, firm_rows, tags)
    R.seed(1989)
    published(lands, firm_rows, venture_rows, loan_rows)
    R.seed(1990)
    made = {"ventures": venture_rows, "countries": lands, "firms": firm_rows, "loans": loan_rows,
            "staff": staff(), "payments": payments(venture_rows), "results": results(venture_rows)}
    people = made["staff"]
    made["meetings"] = meetings_held(meetings, people, random.Random(1991))
    made["tea_prices"] = tea_prices(random.Random(1992))
    made["mechanisms"] = mechanisms()
    made["deals"] = deals(venture_rows, random.Random(2001))
    made["repayments"] = repayments(made["deals"], random.Random(2002))
    made["votes"] = votes(venture_rows, meetings, people, random.Random(1993))
    made["visits"] = visits(venture_rows, people, random.Random(1994))
    made["expenses"] = expenses(made["visits"], people, random.Random(1995))
    made["characters"] = characters(venture_rows, lands, random.Random(1997))
    made["guests"] = guests(made["meetings"], made["characters"], random.Random(1998))
    made["letters"] = signed(letters(venture_rows, people, random.Random(1996)), venture_rows, made["characters"], random.Random(2010))
    for name, rows in made.items():
        body = ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
        (HERE / f"{name}.json").write_text(f"[\n{body}\n]\n", encoding="utf-8", newline="\n")
        print(f"  {name}: {len(rows)} records")


if __name__ == "__main__":
    main()
