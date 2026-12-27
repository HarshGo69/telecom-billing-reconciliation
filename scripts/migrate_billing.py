"""Migrate invoices and payments from Oracle to RDS Postgres, then verify."""
import hashlib
import os
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import oracledb
import psycopg

ROOT = Path(__file__).resolve().parent.parent

# table: (primary key, columns, amount column)
TABLES = {
    "invoices": ("invoice_id",
                 ["invoice_id", "subscription_id", "billing_month",
                  "billed_minutes", "billed_mb", "total_amount", "updated_at"],
                 "total_amount"),
    "payments": ("payment_id",
                 ["payment_id", "invoice_id", "amount", "paid_at"],
                 "amount"),
}


def normalise(column, value):
    """Give Oracle and Postgres values the same text form."""
    if column == "billing_month":
        value = value.date() if isinstance(value, datetime) else value
        return value.isoformat()
    if isinstance(value, datetime):
        return value.isoformat(sep=" ")
    return f"{Decimal(str(value)):.2f}"


def summarise(columns, amount, rows):
    digest = hashlib.sha256()
    total = Decimal("0")
    for row in rows:
        text = "|".join(normalise(c, v) for c, v in zip(columns, row))
        digest.update((text + "\n").encode())
        total += Decimal(str(row[columns.index(amount)]))
    return len(rows), f"{total:.2f}", digest.hexdigest()[:16]


def main():
    oracledb.defaults.fetch_decimals = True
    ora = oracledb.connect(user="telecom", password=os.environ["ORA_PWD"],
                           dsn="localhost:1521/FREEPDB1")
    pg = psycopg.connect(host=os.environ["PG_HOST"], port=5432,
                         dbname="telecom", user="postgres",
                         password=os.environ["PG_PWD"], sslmode="verify-full",
                         sslrootcert=str(ROOT / "global-bundle.pem"),
                         connect_timeout=15)
    report = ["# Migration report", "",
              f"Run: {datetime.now():%Y-%m-%d %H:%M}", "",
              "| Table | Side | Rows | Amount | Checksum | Result |",
              "|---|---|---|---|---|---|"]
    passed = True

    # One transaction: if anything fails, Postgres is left unchanged
    with ora, pg:
        source = ora.cursor()
        target = pg.cursor()
        target.execute("DROP SCHEMA IF EXISTS billing CASCADE")
        schema = (ROOT / "sql/postgres/01_billing_schema.sql").read_text()
        for statement in schema.split(";"):
            if statement.strip():
                target.execute(statement)

        for table, (key, columns, amount) in TABLES.items():
            names = ", ".join(columns)
            source.execute(f"SELECT {names} FROM {table} ORDER BY {key}")
            rows = source.fetchall()
            with target.copy(f"COPY billing.{table} ({names}) FROM STDIN") as copy:
                for row in rows:
                    copy.write_row(row)
            target.execute(
                f"SELECT {names} FROM billing.{table} ORDER BY {key}")
            before = summarise(columns, amount, rows)
            after = summarise(columns, amount, target.fetchall())
            result = "PASS" if before == after else "FAIL"
            passed = passed and before == after
            for side, values in (("Oracle", before), ("Postgres", after)):
                count, total, checksum = values
                report.append(f"| {table} | {side} | {count} | {total} "
                              f"| {checksum} | {result} |")
            print(f"{table}: rows={after[0]} {result}")

    (ROOT / "docs/migration-report.md").write_text("\n".join(report) + "\n")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
