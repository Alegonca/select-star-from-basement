"""Build casebook.duckdb from records/.

The only reshaping: nested lists become their own tables. Everything else,
including text dates and mixed flag styles, stays as written.

    uv run build_db.py

For tests, BASEMENT_RAW names another folder of raw files and BASEMENT_DB another database
file; every script in the repo reads both from here.
"""
import json
import os
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).parent


def _path(var: str, default: Path) -> Path:
    value = os.environ.get(var, "").strip()
    return Path(value).resolve() if value else default


DB = _path("BASEMENT_DB", ROOT / "casebook.duckdb")
RAW = _path("BASEMENT_RAW", ROOT / "records")
DATASETS = ["ventures", "countries", "firms", "loans", "staff", "payments", "results",
            "meetings", "votes", "visits", "expenses", "letters", "tea_prices", "characters", "guests",
            "mechanisms", "deals", "repayments"]

# table name -> (raw file, nested list columns to drop from the base table)
BASE = {
    "ventures": ("ventures", ["Countries", "FirmData", "RegionList", "Tags"]),
    "countries": ("countries", []),
    "firms": ("firms", []),
    "loans": ("loans", ["Country", "Tags", "Topics"]),
    "staff": ("staff", []),
    "payments": ("payments", []),
    "results": ("results", []),
    "meetings": ("meetings", []),
    "votes": ("votes", []),
    "visits": ("visits", []),
    "expenses": ("expenses", []),
    "letters": ("letters", []),
    "tea_prices": ("tea_prices", []),
    "characters": ("characters", []),
    "guests": ("guests", []),
    "mechanisms": ("mechanisms", []),
    "deals": ("deals", []),
    "repayments": ("repayments", []),
}
# table name -> (raw file, key column, nested list column)
LINKS = {
    "venture_countries": ("ventures", "VentureID", "Countries"),
    "venture_firms": ("ventures", "VentureID", "FirmData"),
    "venture_regions": ("ventures", "VentureID", "RegionList"),
    "venture_tags": ("ventures", "VentureID", "Tags"),
    "loan_countries": ("loans", "LoanID", "Country"),
    "loan_tags": ("loans", "LoanID", "Tags"),
    "loan_topics": ("loans", "LoanID", "Topics"),
}
# the columns the build itself cannot do without: the keys and the nested lists
NEEDED = {name: set() for name in DATASETS}
for _raw, _nested in BASE.values():
    NEEDED[_raw].update(_nested)
for _raw, _key, _col in LINKS.values():
    NEEDED[_raw].update((_key, _col))


class DataError(Exception):
    """The raw files are not what the build expects. The text is fit to show to the player."""


def validate(name: str, rows) -> None:
    """Raise DataError unless `rows` looks like the published dataset `name`."""
    if not isinstance(rows, list) or not rows:
        raise DataError(f"the {name} file holds no records")
    if not all(isinstance(r, dict) for r in rows):
        raise DataError(f"the {name} file is not a list of records")
    have = set().union(*(r.keys() for r in rows))
    gone = sorted(NEEDED[name] - have)
    if gone:
        raise DataError(f"the {name} file has lost the column{'s' if len(gone) > 1 else ''} {', '.join(gone)}")


def load(raw: Path, name: str) -> list:
    """One raw file, read and validated."""
    path = raw / f"{name}.json"
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
    except OSError:
        raise DataError(f"the {name} file is missing from {raw}") from None
    except (ValueError, UnicodeError):
        raise DataError(f"the {name} file cannot be read as JSON") from None
    validate(name, rows)
    return rows


def raw_complete(raw: Path = None) -> bool:
    """True if all the record files are there and pass validate()."""
    try:
        for name in DATASETS:
            load(raw or RAW, name)
    except DataError:
        return False
    return True


def src(raw: Path, name: str) -> str:
    path = (raw / f"{name}.json").as_posix().replace("'", "''")
    # dateformat/timestampformat set to a pattern nothing matches, so dates stay text
    return (
        f"read_json('{path}', format='array', sample_size=-1, "
        "dateformat='#no#', timestampformat='#no#')"
    )


def build(raw: Path = None, out: Path = None, say=print) -> Path:
    """Build a database file from the raw files and return its path. Nothing takes the real
    name here: the result is `out` (default: DB with the suffix .building), for the caller to move."""
    raw = raw or RAW
    tmp = out or DB.with_suffix(".building")
    for name in DATASETS:
        load(raw, name)
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.unlink(missing_ok=True)
    con = duckdb.connect(str(tmp))
    try:
        for table, (name, nested) in BASE.items():
            exclude = f"EXCLUDE ({', '.join(nested)})" if nested else ""
            con.execute(f"CREATE TABLE {table} AS SELECT * {exclude} FROM {src(raw, name)}")
        for table, (name, key, col) in LINKS.items():
            con.execute(
                f"CREATE TABLE {table} AS "
                f"SELECT {key}, unnest({col}, recursive := true) FROM {src(raw, name)}"
            )
        for (table,) in con.execute("SHOW TABLES").fetchall():
            n = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            say(f"{table}: {n} rows")
    except duckdb.Error as e:
        con.close()
        tmp.unlink(missing_ok=True)
        raise DataError(f"the raw files could not be turned into tables ({str(e).splitlines()[0][:120]})") from None
    con.close()
    return tmp


def install(tmp: Path) -> None:
    """Give a finished build the real name. Raises DataError if a running game holds the old file."""
    try:
        tmp.replace(DB)
    except PermissionError:
        tmp.unlink(missing_ok=True)
        raise DataError("the database is open in another window. Close the game there, then try again") from None


def ensure(say=print) -> None:
    """Called when the game starts: build the database if there is no usable one. Exits with a plain message,
    never a traceback, if that fails."""
    try:
        ok = DB.is_file() and DB.stat().st_size > 0 and all(
            DB.stat().st_mtime >= (RAW / f"{name}.json").stat().st_mtime for name in DATASETS if (RAW / f"{name}.json").is_file())
        if ok:
            duckdb.connect(str(DB), read_only=True).close()
    except (duckdb.Error, OSError):
        ok = False
    if ok:
        return
    say("Filing the records in their cabinets ...")
    try:
        main(say=lambda *_: None)
    except DataError as e:
        sys.exit(f"\nThe database was not built: {e}.\nDownload the game again, or run: uv run make_records.py")


def main(say=print) -> None:
    install(build(say=say))  # only a finished build takes the real name


if __name__ == "__main__":
    try:
        main()
    except DataError as e:
        sys.exit(f"The database was not rebuilt: {e}.")
    import check
    sys.exit(1 if check.data_report(force=True) else 0)
