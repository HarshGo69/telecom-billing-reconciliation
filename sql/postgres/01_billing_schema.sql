CREATE SCHEMA IF NOT EXISTS billing;

CREATE TABLE billing.invoices (
  invoice_id      BIGINT        PRIMARY KEY,
  subscription_id BIGINT        NOT NULL,
  billing_month   DATE          NOT NULL,
  billed_minutes  NUMERIC(10,2) NOT NULL,
  billed_mb       NUMERIC(12,2) NOT NULL,
  total_amount    NUMERIC(12,2) NOT NULL,
  updated_at      TIMESTAMP     NOT NULL
);

CREATE TABLE billing.payments (
  payment_id BIGINT        PRIMARY KEY,
  invoice_id BIGINT        NOT NULL REFERENCES billing.invoices,
  amount     NUMERIC(12,2) NOT NULL,
  paid_at    TIMESTAMP     NOT NULL
);
