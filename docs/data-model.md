# Data model

## Sources
- Oracle: plans, customers, subscriptions, invoices, payments (legacy)
- RDS Postgres: invoices and payments after migration
- S3: daily call record CSV files

## Call record file
| Column | Type |
|---|---|
| cdr_id | string |
| msisdn | string |
| event_type | voice or data |
| start_time | timestamp |
| duration_sec | integer |
| data_mb | decimal |

## Planted errors
1. Usage with no invoice
2. Billed usage lower than actual
3. Total does not match plan rates
4. Duplicate call records
5. Billing after subscription end date
6. Call records for unknown numbers
