"""Create the Oracle tables and load the generated CSV files."""
import csv
import os
from datetime import datetime
from pathlib import Path

import oracledb

ROOT = Path(__file__).resolve().parent.parent
TABLES = ["plans", "customers", "subscriptions", "invoices", "payments"]


def is_date(column):
    return column.endswith(("_at", "_date")) or column == "billing_month"


def convert(column, value):
    if value == "":
        return None
    return datetime.fromisoformat(value) if is_date(column) else value


def main():
    password = os.environ["ORA_PWD"]
    with oracledb.connect(user="telecom", password=password,
                          dsn="localhost:1521/FREEPDB1") as conn:
        cur = conn.cursor()

        # Drop existing tables so the script can be run again
        for table in reversed(TABLES):
            try:
                cur.execute(f"DROP TABLE {table} CASCADE CONSTRAINTS")
            except oracledb.DatabaseError as exc:
                if "ORA-00942" not in str(exc):
                    raise

        schema = (ROOT / "sql/oracle/01_schema.sql").read_text()
        for statement in schema.split(";"):
            if statement.strip():
                cur.execute(statement)

        for table in TABLES:
            with open(ROOT / f"data/oracle/{table}.csv", newline="") as f:
                reader = csv.reader(f)
                columns = next(reader)
                rows = [[convert(c, v) for c, v in zip(columns, row)]
                        for row in reader]
            binds = ", ".join(f":{i}" for i in range(1, len(columns) + 1))
            cur.setinputsizes(*[oracledb.DB_TYPE_TIMESTAMP if is_date(c)
                                else None for c in columns])
            cur.executemany(
                f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({binds})",
                rows)
            print(f"{table}: {len(rows)} rows")
        conn.commit()


if __name__ == "__main__":
    main()
