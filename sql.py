"""Run SQL against casebook.duckdb (read-only).

    uv run sql.py                      list tables
    uv run sql.py ventures             describe one table
    uv run sql.py save/answers/001.sql      run a file
    uv run sql.py "select 42"          run a query
"""
import sys
from pathlib import Path

import duckdb

from build_db import DB
from check import read_sql_file

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).parent


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    arg = " ".join(sys.argv[1:]).strip()
    if not arg:
        query = (
            "SELECT table_name AS 'table', estimated_size AS 'rows', column_count AS 'columns' "
            "FROM duckdb_tables() ORDER BY table_name"
        )
    elif Path(arg).is_file():
        query = read_sql_file(Path(arg))
    elif arg.isidentifier():
        query = f"DESCRIBE {arg}"
    else:
        query = arg
    try:
        result = con.sql(query)
    except duckdb.Error as e:
        sys.exit(f"SQL error: {e}")
    if result is None:
        print("(no result)")
    else:
        result.show(max_rows=200, max_width=220)


if __name__ == "__main__":
    main()
