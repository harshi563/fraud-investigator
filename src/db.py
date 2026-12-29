from pathlib import Path

import duckdb

ROOT = Path(__file__).parent.parent
SCHEMA_PATH = ROOT / "sql" / "schema.sql"
DB_PATH = ROOT / "data" / "processed" / "fraud.duckdb"


def build_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # all the data is simulated, so it's easier to rebuild than to update old tables
    DB_PATH.unlink(missing_ok=True)

    con = duckdb.connect(str(DB_PATH))
    con.execute(SCHEMA_PATH.read_text())
    return con


if __name__ == "__main__":
    con = build_database()
    print(con.execute("SHOW TABLES").fetchall())
    con.close()