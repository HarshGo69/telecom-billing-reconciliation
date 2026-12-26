CREATE TABLE plans (
  plan_id          NUMBER(5)     PRIMARY KEY,
  plan_name        VARCHAR2(50)  NOT NULL,
  monthly_fee      NUMBER(10,2)  NOT NULL,
  included_minutes NUMBER(8)     NOT NULL,
  included_mb      NUMBER(10)    NOT NULL,
  rate_per_min     NUMBER(8,4)   NOT NULL,
  rate_per_mb      NUMBER(8,4)   NOT NULL,
  updated_at       TIMESTAMP     NOT NULL
);

CREATE TABLE customers (
  customer_id NUMBER(10)    PRIMARY KEY,
  full_name   VARCHAR2(100) NOT NULL,
  city        VARCHAR2(50)  NOT NULL,
  status      VARCHAR2(10)  NOT NULL,
  updated_at  TIMESTAMP     NOT NULL
);

CREATE TABLE subscriptions (
  subscription_id NUMBER(10)   PRIMARY KEY,
  customer_id     NUMBER(10)   NOT NULL REFERENCES customers,
  plan_id         NUMBER(5)    NOT NULL REFERENCES plans,
  msisdn          VARCHAR2(15) NOT NULL,
  start_date      DATE         NOT NULL,
  end_date        DATE,
  updated_at      TIMESTAMP    NOT NULL
);

CREATE TABLE invoices (
  invoice_id      NUMBER(12)   PRIMARY KEY,
  subscription_id NUMBER(10)   NOT NULL REFERENCES subscriptions,
  billing_month   DATE         NOT NULL,
  billed_minutes  NUMBER(10,2) NOT NULL,
  billed_mb       NUMBER(12,2) NOT NULL,
  total_amount    NUMBER(12,2) NOT NULL,
  updated_at      TIMESTAMP    NOT NULL
);

CREATE TABLE payments (
  payment_id NUMBER(12)   PRIMARY KEY,
  invoice_id NUMBER(12)   NOT NULL REFERENCES invoices,
  amount     NUMBER(12,2) NOT NULL,
  paid_at    TIMESTAMP    NOT NULL
);
