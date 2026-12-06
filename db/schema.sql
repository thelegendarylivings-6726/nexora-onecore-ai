-- Nexora OneCore transactional order/payment foundation.
-- Apply to PostgreSQL only after provisioning a production database.
-- Checkout MUST remain disabled until a verified provider adapter is deployed.
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS onecore_orders (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  customer_email TEXT NOT NULL,
  product_code TEXT NOT NULL,
  amount_minor BIGINT NOT NULL CHECK (amount_minor > 0),
  currency CHAR(3) NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending_payment'
    CHECK (status IN ('pending_payment','paid','processing','completed','cancelled','payment_failed','refund_pending','refunded')),
  idempotency_key TEXT NOT NULL UNIQUE,
  provider_reference TEXT UNIQUE,
  paid_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS onecore_orders_customer_created_idx
  ON onecore_orders (customer_email, created_at DESC);

CREATE TABLE IF NOT EXISTS onecore_payment_attempts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id UUID NOT NULL REFERENCES onecore_orders(id),
  provider TEXT NOT NULL,
  provider_payment_id TEXT,
  idempotency_key TEXT NOT NULL UNIQUE,
  amount_minor BIGINT NOT NULL CHECK (amount_minor > 0),
  currency CHAR(3) NOT NULL,
  status TEXT NOT NULL DEFAULT 'created'
    CHECK (status IN ('created','pending','succeeded','failed','cancelled','expired','refunded')),
  verified_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (provider, provider_payment_id)
);

-- At most one successful charge can be associated with any order.
CREATE UNIQUE INDEX IF NOT EXISTS onecore_one_successful_payment_per_order
  ON onecore_payment_attempts(order_id) WHERE status = 'succeeded';

CREATE TABLE IF NOT EXISTS onecore_webhook_events (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  provider TEXT NOT NULL,
  provider_event_id TEXT NOT NULL,
  signature_verified BOOLEAN NOT NULL DEFAULT FALSE,
  payload JSONB NOT NULL,
  processed_at TIMESTAMPTZ,
  received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (provider, provider_event_id)
);

CREATE TABLE IF NOT EXISTS onecore_email_outbox (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id UUID NOT NULL REFERENCES onecore_orders(id),
  event_type TEXT NOT NULL,
  dedupe_key TEXT NOT NULL UNIQUE,
  recipient TEXT NOT NULL,
  payload JSONB NOT NULL,
  status TEXT NOT NULL DEFAULT 'queued'
    CHECK (status IN ('queued','sending','sent','retry','dead')),
  attempts INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
  next_attempt_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  sent_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS onecore_outbox_ready_idx
  ON onecore_email_outbox(status, next_attempt_at) WHERE status IN ('queued','retry');

-- Security invariant for the future API implementation:
-- Only server-side provider verification may set a payment to succeeded.
-- A browser redirect is never proof of payment. Webhook retries must be
-- deduplicated by (provider, provider_event_id) and processed transactionally.
-- Insert the verified webhook event, lock the order/payment rows, update both
-- statuses and enqueue the email outbox row in ONE database transaction.
