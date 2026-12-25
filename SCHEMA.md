# Schema

Twenty-five tables in `casebook.duckdb`, built from the invented records in `records/`. `uv run sql.py`
lists the tables with their counts, and `uv run sql.py <table>` shows a table's columns.

## The cabinets

| Table | One row is |
|---|---|
| `ventures` | a venture the house backed at a meeting: house money, outside money, meeting (`Meeting`, `MeetingDate`), trade, ownership, scale, risk class, customers it expects, and the share of them who come back |
| `countries` | a country: region, subregion, income group, island and FirstCall flags, and its totals |
| `firms` | a registered firm: type, size, registration date, and its totals |
| `loans` | a starter loan: amounts asked, lent and paid, dates, partner, status |
| `payments` | one instalment of a venture: when it was due, when it was paid, how much |
| `results` | one yearly form of a venture: what it counts (cups of tea, umbrellas, apologies), its target, and how far it has got so far |
| `meetings` | a meeting: day, room, who took the chair, cups served, biscuits left |
| `votes` | one person's vote on one venture |
| `visits` | somebody from the house going to look at a venture: who, where, when, a score out of ten and a remark |
| `expenses` | a claim for money back, with the visit it belongs to if there is one |
| `letters` | a letter from the public: about which venture, what kind, who signed it if it was one of the regulars, and who answered it |
| `tea_prices` | what the canteen charges for a cup, and from which day, in sparks |
| `mechanisms` | a way to pay for a venture, from a plain loan to one repaid in fondue: its kind, yearly rate in percent, number of years, the one day of the week it holds on if there is one, what it is repaid in, and what one of those is worth in voltines |
| `deals` | one venture paid for in one of those ways: the amount, when it was signed, when it is due, and the earlier deal it renews if it does |
| `repayments` | something that came back on a deal: when, and how many, in whatever the mechanism is repaid in |
| `characters` | one of the regulars, who turn up without working here: hair, home, saying, favourite venture |
| `guests` | one of the regulars turning up at a meeting: asked or not, how they came in, biscuits taken |
| `staff` | a person who works, or worked, in the building, and who they report to |

## Lists on those records

| Table | One row is |
|---|---|
| `venture_countries` | a country on a venture |
| `venture_firms` | a firm on a venture |
| `venture_regions` | a region on a venture |
| `venture_tags` | a tag on a venture |
| `loan_countries` | a country on a starter loan |
| `loan_tags` | a tag on a starter loan |
| `loan_topics` | a tag on a starter loan, from a second list |

## Worth knowing

- Money is in voltines. There are a hundred sparks to the voltine, and nobody files the sparks, except the canteen.
- `IncomeGroup` is counted in lights, from `One light` (lowest) to `Four lights` (highest).
- `Island` marks a country made of islands. `FirstCall` marks a country on the first-call list: the
  ones the building rings first.
- Dates are text, in more than one format.
- Flags are true/false in some tables and 0/1 in others.
- Nothing has been tidied. Two lists of the same thing do not always agree, and an empty field is
  not a zero.
