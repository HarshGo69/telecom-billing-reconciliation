"""Synthetic telecom data with planted billing errors (standard library only)."""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

random.seed(42)
OUT = Path(__file__).resolve().parent.parent / "data"
MONTH_START, DAYS = date(2026, 11, 1), 30
STAMP = "2026-10-31 00:00:00"

# id, name, fee, included minutes, included MB, rate per minute, rate per MB
PLANS = [
    (1, "Basic", 199, 100, 2000, 1.0, 0.10),
    (2, "Standard", 399, 300, 5000, 0.8, 0.05),
    (3, "Plus", 599, 600, 10000, 0.6, 0.03),
    (4, "Max", 999, 2000, 30000, 0.5, 0.02),
]
CITIES = ["Chennai", "Mumbai", "Delhi", "Pune", "Bengaluru", "Hyderabad"]


def write(path, header, rows):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    return len(rows)


def total(plan, minutes, mb):
    _, _, fee, inc_min, inc_mb, rate_min, rate_mb = plan
    return round(fee + max(0, minutes - inc_min) * rate_min
                 + max(0, mb - inc_mb) * rate_mb, 2)


customers, subs = [], []
for i in range(1, 1001):
    ended = i > 950  # last 50 subscriptions ended before the billing month
    customers.append((i, f"Customer {i:04d}", random.choice(CITIES),
                      "INACTIVE" if ended else "ACTIVE", STAMP))
    subs.append((i, i, random.randint(1, 4), f"90000{i:05d}", "2026-01-01",
                 "2026-10-15" if ended else "", STAMP))

cdrs = {d: [] for d in range(DAYS)}
usage = {s[0]: [0, 0.0] for s in subs}  # seconds, MB
cdr_no = 0


def add_cdr(day, msisdn, kind, seconds, mb):
    global cdr_no
    cdr_no += 1
    start = datetime.combine(MONTH_START + timedelta(day), datetime.min.time())
    start += timedelta(seconds=random.randrange(86400))
    cdrs[day].append((f"C{cdr_no:08d}", msisdn, kind, start, seconds, mb))


for sub in subs[:950]:
    for day in range(DAYS):
        for _ in range(random.randint(0, 4)):
            seconds = random.randint(60, 600)
            usage[sub[0]][0] += seconds
            add_cdr(day, sub[3], "voice", seconds, 0)
        for _ in range(random.randint(0, 2)):
            mb = round(random.uniform(20, 500), 2)
            usage[sub[0]][1] += mb
            add_cdr(day, sub[3], "data", 0, mb)

# Each active subscription gets at most one error type
picked = random.sample(range(1, 951), 60)
no_invoice, under, wrong = set(picked[:20]), set(picked[20:40]), set(picked[40:])
after_end = set(random.sample(range(951, 1001), 10))
errors = []
invoices, payments = [], []

for sub in subs:
    sid, plan = sub[0], PLANS[sub[2] - 1]
    if sid > 950 and sid not in after_end:
        continue
    if sid in no_invoice:
        errors.append(("unbilled_usage", sid))
        continue
    minutes = round(usage[sid][0] / 60, 2)
    mb = round(usage[sid][1], 2)
    if sid in under:
        minutes, mb = round(minutes * 0.7, 2), round(mb * 0.7, 2)
        errors.append(("under_billed_usage", sid))
    amount = total(plan, minutes, mb)
    if sid in wrong:
        amount = round(amount * 1.1, 2)
        errors.append(("wrong_total", sid))
    if sid in after_end:
        errors.append(("billed_after_end", sid))
    inv = len(invoices) + 1
    invoices.append((inv, sid, MONTH_START, minutes, mb, amount,
                     "2026-12-01 00:00:00"))
    if random.random() < 0.9:
        payments.append((len(payments) + 1, inv, amount,
                         f"2026-12-{random.randint(2, 20):02d} 12:00:00"))

everything = [row for rows in cdrs.values() for row in rows]
for row in random.sample(everything, 200):
    cdrs[(row[3].date() - MONTH_START).days].append(row)
    errors.append(("duplicate_cdr", row[0]))
for i in range(100):
    add_cdr(random.randrange(DAYS), f"99999{i:05d}", "voice",
            random.randint(60, 600), 0)
    errors.append(("unknown_number", f"C{cdr_no:08d}"))

write("oracle/plans.csv",
      ["plan_id", "plan_name", "monthly_fee", "included_minutes",
       "included_mb", "rate_per_min", "rate_per_mb", "updated_at"],
      [p + (STAMP,) for p in PLANS])
write("oracle/customers.csv",
      ["customer_id", "full_name", "city", "status", "updated_at"], customers)
write("oracle/subscriptions.csv",
      ["subscription_id", "customer_id", "plan_id", "msisdn", "start_date",
       "end_date", "updated_at"], subs)
n_inv = write("oracle/invoices.csv",
              ["invoice_id", "subscription_id", "billing_month",
               "billed_minutes", "billed_mb", "total_amount", "updated_at"],
              invoices)
n_pay = write("oracle/payments.csv",
              ["payment_id", "invoice_id", "amount", "paid_at"], payments)
n_cdr = 0
for day, rows in cdrs.items():
    name = f"cdr/cdr_{MONTH_START + timedelta(day):%Y%m%d}.csv"
    n_cdr += write(name, ["cdr_id", "msisdn", "event_type", "start_time",
                          "duration_sec", "data_mb"], rows)
write("expected/errors.csv", ["error_type", "key"], errors)

print(f"invoices={n_inv} payments={n_pay} cdr_rows={n_cdr} errors={len(errors)}")
