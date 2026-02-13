-- =============================================================
-- TOCKENS: FULL POSTGRESQL SCHEMA + FUNCTIONS + VIEWS + TRIGGERS
-- Run with: psql -U <user> -d <db> -f sql/full_postgres_schema.sql
-- =============================================================

BEGIN;

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- =============================================================
-- Core auth table (minimal required for FK from tokens app)
-- =============================================================
CREATE TABLE IF NOT EXISTS auth_user (
    id BIGSERIAL PRIMARY KEY,
    password VARCHAR(128) NOT NULL,
    last_login TIMESTAMPTZ NULL,
    is_superuser BOOLEAN NOT NULL DEFAULT FALSE,
    username VARCHAR(150) NOT NULL UNIQUE,
    first_name VARCHAR(150) NOT NULL DEFAULT '',
    last_name VARCHAR(150) NOT NULL DEFAULT '',
    email VARCHAR(254) NOT NULL DEFAULT '',
    is_staff BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    date_joined TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- =============================================================
-- Domain tables
-- =============================================================
CREATE TABLE IF NOT EXISTS tokens_issuer (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    cash_balance NUMERIC(20,2) NOT NULL DEFAULT 0.00
);

CREATE TABLE IF NOT EXISTS tokens_token (
    id BIGSERIAL PRIMARY KEY,
    issuer_id BIGINT NOT NULL REFERENCES tokens_issuer(id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    max_supply NUMERIC(30,8) NULL,
    total_minted NUMERIC(30,8) NOT NULL DEFAULT 0,
    price NUMERIC(20,8) NOT NULL DEFAULT 0,
    base_price NUMERIC(20,8) NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    description TEXT NOT NULL DEFAULT '',
    CONSTRAINT ck_tokens_token_non_negative_price CHECK (price >= 0),
    CONSTRAINT ck_tokens_token_non_negative_base_price CHECK (base_price >= 0),
    CONSTRAINT ck_tokens_token_non_negative_minted CHECK (total_minted >= 0),
    CONSTRAINT ck_tokens_token_supply_relation CHECK (max_supply IS NULL OR max_supply >= total_minted)
);

CREATE TABLE IF NOT EXISTS tokens_label (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    token_display_name VARCHAR(200) NOT NULL DEFAULT '',
    cash_balance NUMERIC(20,2) NOT NULL DEFAULT 0.00,
    avatar_url VARCHAR(200) NOT NULL DEFAULT '',
    popularity_score NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    profitability_score NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    sales_limit NUMERIC(20,2) NOT NULL DEFAULT 0.00,
    primary_token_id BIGINT NULL REFERENCES tokens_token(id) ON DELETE RESTRICT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS tokens_investor (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    cash_balance NUMERIC(20,2) NOT NULL DEFAULT 0.00
);

CREATE TABLE IF NOT EXISTS tokens_emission (
    id BIGSERIAL PRIMARY KEY,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    issuer_id BIGINT NOT NULL REFERENCES tokens_issuer(id) ON DELETE CASCADE,
    amount NUMERIC(30,8) NOT NULL,
    price_per_token NUMERIC(20,8) NOT NULL DEFAULT 0,
    comment VARCHAR(255) NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_tokens_emission_positive_amount CHECK (amount > 0),
    CONSTRAINT ck_tokens_emission_non_negative_price CHECK (price_per_token >= 0)
);

CREATE TABLE IF NOT EXISTS tokens_dealemitterlabel (
    id BIGSERIAL PRIMARY KEY,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    emitter_id BIGINT NOT NULL REFERENCES tokens_issuer(id) ON DELETE CASCADE,
    label_id BIGINT NOT NULL REFERENCES tokens_label(id) ON DELETE CASCADE,
    amount NUMERIC(30,8) NOT NULL,
    price_per_token NUMERIC(20,8) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_tokens_dealemitterlabel_positive_amount CHECK (amount > 0),
    CONSTRAINT ck_tokens_dealemitterlabel_non_negative_price CHECK (price_per_token >= 0)
);

CREATE TABLE IF NOT EXISTS tokens_deallabelinvestor (
    id BIGSERIAL PRIMARY KEY,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    label_id BIGINT NOT NULL REFERENCES tokens_label(id) ON DELETE CASCADE,
    investor_id BIGINT NOT NULL REFERENCES tokens_investor(id) ON DELETE CASCADE,
    amount NUMERIC(30,8) NOT NULL,
    price_per_token NUMERIC(20,8) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_tokens_deallabelinvestor_positive_amount CHECK (amount > 0),
    CONSTRAINT ck_tokens_deallabelinvestor_non_negative_price CHECK (price_per_token >= 0)
);

CREATE TABLE IF NOT EXISTS tokens_labelbalance (
    id BIGSERIAL PRIMARY KEY,
    label_id BIGINT NOT NULL REFERENCES tokens_label(id) ON DELETE CASCADE,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    amount NUMERIC(30,8) NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_tokens_labelbalance UNIQUE (label_id, token_id),
    CONSTRAINT ck_tokens_labelbalance_non_negative CHECK (amount >= 0)
);

CREATE TABLE IF NOT EXISTS tokens_investorbalance (
    id BIGSERIAL PRIMARY KEY,
    investor_id BIGINT NOT NULL REFERENCES tokens_investor(id) ON DELETE CASCADE,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    amount NUMERIC(30,8) NOT NULL DEFAULT 0,
    invested_sum NUMERIC(20,2) NOT NULL DEFAULT 0.00,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_tokens_investorbalance UNIQUE (investor_id, token_id),
    CONSTRAINT ck_tokens_investorbalance_non_negative_amount CHECK (amount >= 0),
    CONSTRAINT ck_tokens_investorbalance_non_negative_sum CHECK (invested_sum >= 0)
);

CREATE TABLE IF NOT EXISTS tokens_payout (
    id BIGSERIAL PRIMARY KEY,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    investor_id BIGINT NOT NULL REFERENCES tokens_investor(id) ON DELETE CASCADE,
    amount NUMERIC(20,8) NOT NULL,
    percent NUMERIC(5,2) NOT NULL,
    payout_sum NUMERIC(20,2) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_tokens_payout_non_negative_amount CHECK (amount >= 0),
    CONSTRAINT ck_tokens_payout_percent_range CHECK (percent >= 0 AND percent <= 100),
    CONSTRAINT ck_tokens_payout_non_negative_sum CHECK (payout_sum >= 0)
);

CREATE TABLE IF NOT EXISTS tokens_holding (
    id BIGSERIAL PRIMARY KEY,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    label_id BIGINT NULL REFERENCES tokens_label(id) ON DELETE CASCADE,
    investor_id BIGINT NULL REFERENCES tokens_investor(id) ON DELETE CASCADE,
    quantity NUMERIC(30,8) NOT NULL DEFAULT 0,
    CONSTRAINT ck_tokens_holding_non_negative_qty CHECK (quantity >= 0),
    CONSTRAINT ck_tokens_holding_owner_xor CHECK (
        (label_id IS NOT NULL AND investor_id IS NULL)
        OR (label_id IS NULL AND investor_id IS NOT NULL)
    )
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_tokens_holding_token_label
    ON tokens_holding(token_id, label_id)
    WHERE label_id IS NOT NULL;

CREATE UNIQUE INDEX IF NOT EXISTS uq_tokens_holding_token_investor
    ON tokens_holding(token_id, investor_id)
    WHERE investor_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS tokens_transaction (
    id BIGSERIAL PRIMARY KEY,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    tx_type VARCHAR(40) NOT NULL,
    quantity NUMERIC(30,8) NOT NULL,
    price_per_unit NUMERIC(20,8) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    from_name VARCHAR(200) NULL,
    to_name VARCHAR(200) NULL,
    CONSTRAINT ck_tokens_transaction_positive_qty CHECK (quantity > 0),
    CONSTRAINT ck_tokens_transaction_non_negative_price CHECK (price_per_unit >= 0)
);

CREATE TABLE IF NOT EXISTS tokens_pricehistory (
    id BIGSERIAL PRIMARY KEY,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    price NUMERIC(20,8) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_tokens_pricehistory_non_negative CHECK (price >= 0)
);

CREATE TABLE IF NOT EXISTS tokens_userprofile (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL UNIQUE REFERENCES auth_user(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL,
    issuer_id BIGINT NULL REFERENCES tokens_issuer(id) ON DELETE SET NULL,
    label_id BIGINT NULL REFERENCES tokens_label(id) ON DELETE SET NULL,
    investor_id BIGINT NULL REFERENCES tokens_investor(id) ON DELETE SET NULL,
    CONSTRAINT ck_tokens_userprofile_role CHECK (role IN ('issuer','label','investor'))
);

CREATE TABLE IF NOT EXISTS tokens_userpreference (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL UNIQUE REFERENCES auth_user(id) ON DELETE CASCADE,
    theme VARCHAR(20) NOT NULL DEFAULT 'light',
    date_format VARCHAR(20) NOT NULL DEFAULT 'DD.MM.YYYY',
    time_format VARCHAR(10) NOT NULL DEFAULT '24h',
    number_format VARCHAR(20) NOT NULL DEFAULT '1 234,56',
    page_size INTEGER NOT NULL DEFAULT 20,
    default_currency VARCHAR(10) NOT NULL DEFAULT 'USD',
    telegram_chat_id VARCHAR(32) NOT NULL DEFAULT '',
    hotkeys JSONB NOT NULL DEFAULT '{}'::jsonb,
    saved_filters JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_tokens_userpreference_theme CHECK (theme IN ('light','dark')),
    CONSTRAINT ck_tokens_userpreference_date_format CHECK (date_format IN ('DD.MM.YYYY','YYYY-MM-DD')),
    CONSTRAINT ck_tokens_userpreference_time_format CHECK (time_format IN ('24h','12h')),
    CONSTRAINT ck_tokens_userpreference_page_size CHECK (page_size >= 5 AND page_size <= 200)
);

CREATE TABLE IF NOT EXISTS tokens_tokenorder (
    id BIGSERIAL PRIMARY KEY,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    issuer_id BIGINT NULL REFERENCES tokens_issuer(id) ON DELETE SET NULL,
    label_id BIGINT NULL REFERENCES tokens_label(id) ON DELETE SET NULL,
    investor_id BIGINT NULL REFERENCES tokens_investor(id) ON DELETE SET NULL,
    order_type VARCHAR(32) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'NEW',
    quantity NUMERIC(30,8) NOT NULL,
    price_per_unit NUMERIC(20,8) NOT NULL,
    created_by_id BIGINT NULL REFERENCES auth_user(id) ON DELETE SET NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    processed_at TIMESTAMPTZ NULL,
    paid_at TIMESTAMPTZ NULL,
    reserved_amount NUMERIC(30,8) NOT NULL DEFAULT 0,
    investment_amount NUMERIC(20,2) NULL,
    investment_term_days INTEGER NULL,
    payment_method VARCHAR(16) NOT NULL DEFAULT '',
    payment_reference VARCHAR(255) NOT NULL DEFAULT '',
    CONSTRAINT ck_tokens_tokenorder_order_type CHECK (order_type IN ('LABEL_PURCHASE','INVESTOR_PURCHASE','INVESTOR_SELL')),
    CONSTRAINT ck_tokens_tokenorder_status CHECK (status IN ('NEW','APPROVED','WAIT_PAYMENT','REJECTED','FILLED')),
    CONSTRAINT ck_tokens_tokenorder_positive_qty CHECK (quantity > 0),
    CONSTRAINT ck_tokens_tokenorder_positive_price CHECK (price_per_unit > 0),
    CONSTRAINT ck_tokens_tokenorder_non_negative_reserved CHECK (reserved_amount >= 0),
    CONSTRAINT ck_tokens_tokenorder_non_negative_investment CHECK (investment_amount IS NULL OR investment_amount >= 0),
    CONSTRAINT ck_tokens_tokenorder_non_negative_term CHECK (investment_term_days IS NULL OR investment_term_days >= 0),
    CONSTRAINT ck_tokens_tokenorder_payment_method CHECK (payment_method IN ('', 'sbp','card','other'))
);

CREATE TABLE IF NOT EXISTS tokens_dividendschedule (
    id BIGSERIAL PRIMARY KEY,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    percentage NUMERIC(5,2) NOT NULL,
    scheduled_for TIMESTAMPTZ NOT NULL,
    description VARCHAR(255) NOT NULL DEFAULT '',
    status VARCHAR(20) NOT NULL DEFAULT 'PLANNED',
    created_by_id BIGINT NULL REFERENCES auth_user(id) ON DELETE SET NULL,
    executed_at TIMESTAMPTZ NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_tokens_dividendschedule_percentage CHECK (percentage >= 0.01 AND percentage <= 100),
    CONSTRAINT ck_tokens_dividendschedule_status CHECK (status IN ('PLANNED','EXECUTED','CANCELLED'))
);

CREATE TABLE IF NOT EXISTS tokens_dividendpayout (
    id BIGSERIAL PRIMARY KEY,
    schedule_id BIGINT NOT NULL REFERENCES tokens_dividendschedule(id) ON DELETE CASCADE,
    investor_id BIGINT NOT NULL REFERENCES tokens_investor(id) ON DELETE CASCADE,
    holding_quantity NUMERIC(30,8) NOT NULL DEFAULT 0,
    payout_amount NUMERIC(20,2) NOT NULL DEFAULT 0.00,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    paid_at TIMESTAMPTZ NULL,
    CONSTRAINT uq_tokens_dividendpayout UNIQUE (schedule_id, investor_id),
    CONSTRAINT ck_tokens_dividendpayout_non_negative_holding CHECK (holding_quantity >= 0),
    CONSTRAINT ck_tokens_dividendpayout_non_negative_amount CHECK (payout_amount >= 0),
    CONSTRAINT ck_tokens_dividendpayout_status CHECK (status IN ('PENDING','PAID','FAILED'))
);

CREATE TABLE IF NOT EXISTS tokens_analyticssnapshot (
    id BIGSERIAL PRIMARY KEY,
    token_id BIGINT NOT NULL REFERENCES tokens_token(id) ON DELETE CASCADE,
    as_of TIMESTAMPTZ NOT NULL,
    total_labels INTEGER NOT NULL DEFAULT 0,
    total_investors INTEGER NOT NULL DEFAULT 0,
    label_inventory NUMERIC(30,8) NOT NULL DEFAULT 0,
    investor_inventory NUMERIC(30,8) NOT NULL DEFAULT 0,
    average_price NUMERIC(20,8) NOT NULL DEFAULT 0,
    notes VARCHAR(255) NOT NULL DEFAULT '',
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_tokens_analyticssnapshot UNIQUE (token_id, as_of),
    CONSTRAINT ck_tokens_analyticssnapshot_non_negative_labels CHECK (total_labels >= 0),
    CONSTRAINT ck_tokens_analyticssnapshot_non_negative_investors CHECK (total_investors >= 0)
);

CREATE TABLE IF NOT EXISTS tokens_announcement (
    id BIGSERIAL PRIMARY KEY,
    issuer_id BIGINT NOT NULL REFERENCES tokens_issuer(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    audience VARCHAR(20) NOT NULL DEFAULT 'all',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_tokens_announcement_audience CHECK (audience IN ('all','label','investor'))
);

CREATE TABLE IF NOT EXISTS tokens_tokencreationrequest (
    id BIGSERIAL PRIMARY KEY,
    issuer_id BIGINT NOT NULL REFERENCES tokens_issuer(id) ON DELETE CASCADE,
    label_id BIGINT NULL REFERENCES tokens_label(id) ON DELETE SET NULL,
    token_name VARCHAR(200) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    quantity NUMERIC(30,8) NOT NULL,
    price NUMERIC(20,8) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status VARCHAR(20) NOT NULL DEFAULT 'NEW',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_tokens_tokencreationrequest_positive_qty CHECK (quantity > 0),
    CONSTRAINT ck_tokens_tokencreationrequest_positive_price CHECK (price > 0),
    CONSTRAINT ck_tokens_tokencreationrequest_status CHECK (status IN ('NEW','APPROVED','REJECTED','FULFILLED'))
);

-- =============================================================
-- Indexes
-- =============================================================
CREATE INDEX IF NOT EXISTS ix_tokens_token_issuer_id ON tokens_token(issuer_id);
CREATE INDEX IF NOT EXISTS ix_tokens_tokenorder_token_order_type ON tokens_tokenorder(token_id, order_type);
CREATE INDEX IF NOT EXISTS ix_tokens_tokenorder_status ON tokens_tokenorder(status);
CREATE INDEX IF NOT EXISTS ix_tokens_pricehistory_token_created ON tokens_pricehistory(token_id, created_at DESC);
CREATE INDEX IF NOT EXISTS ix_tokens_holding_token ON tokens_holding(token_id);
CREATE INDEX IF NOT EXISTS ix_tokens_analyticssnapshot_as_of ON tokens_analyticssnapshot(as_of);

-- =============================================================
-- Audit table + trigger function
-- =============================================================
CREATE TABLE IF NOT EXISTS audit_log (
    id BIGSERIAL PRIMARY KEY,
    username TEXT,
    action TEXT,
    table_name TEXT,
    row_id TEXT,
    changed_at TIMESTAMPTZ DEFAULT NOW(),
    before_data JSONB,
    after_data JSONB
);

CREATE OR REPLACE FUNCTION audit_if_changed() RETURNS trigger AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        INSERT INTO audit_log(username, action, table_name, row_id, before_data, after_data)
        VALUES (current_setting('app.current_user', true), TG_OP, TG_TABLE_NAME, OLD.id::text, to_jsonb(OLD), NULL);
        RETURN OLD;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO audit_log(username, action, table_name, row_id, before_data, after_data)
        VALUES (current_setting('app.current_user', true), TG_OP, TG_TABLE_NAME, NEW.id::text, to_jsonb(OLD), to_jsonb(NEW));
        RETURN NEW;
    ELSIF TG_OP = 'INSERT' THEN
        INSERT INTO audit_log(username, action, table_name, row_id, before_data, after_data)
        VALUES (current_setting('app.current_user', true), TG_OP, TG_TABLE_NAME, NEW.id::text, NULL, to_jsonb(NEW));
        RETURN NEW;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_token') THEN
        EXECUTE 'CREATE TRIGGER trg_audit_tokens_token AFTER INSERT OR UPDATE OR DELETE ON tokens_token FOR EACH ROW EXECUTE FUNCTION audit_if_changed();';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_holding') THEN
        EXECUTE 'CREATE TRIGGER trg_audit_tokens_holding AFTER INSERT OR UPDATE OR DELETE ON tokens_holding FOR EACH ROW EXECUTE FUNCTION audit_if_changed();';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_transaction') THEN
        EXECUTE 'CREATE TRIGGER trg_audit_tokens_transaction AFTER INSERT OR UPDATE OR DELETE ON tokens_transaction FOR EACH ROW EXECUTE FUNCTION audit_if_changed();';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_pricehistory') THEN
        EXECUTE 'CREATE TRIGGER trg_audit_tokens_pricehistory AFTER INSERT OR UPDATE OR DELETE ON tokens_pricehistory FOR EACH ROW EXECUTE FUNCTION audit_if_changed();';
    END IF;
END;
$$;

-- =============================================================
-- Business functions (procedures via plpgsql functions)
-- =============================================================
CREATE OR REPLACE FUNCTION sp_issue_tokens(
    p_issuer_id BIGINT,
    p_token_id BIGINT,
    p_label_id BIGINT,
    p_quantity NUMERIC,
    p_price_per_unit NUMERIC
) RETURNS void AS $$
DECLARE
    v_token tokens_token;
    v_total NUMERIC := p_quantity * p_price_per_unit;
BEGIN
    SELECT * INTO v_token FROM tokens_token WHERE id = p_token_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Token % not found', p_token_id;
    END IF;
    IF v_token.issuer_id <> p_issuer_id THEN
        RAISE EXCEPTION 'Issuer % does not own token %', p_issuer_id, p_token_id;
    END IF;
    IF v_token.max_supply IS NOT NULL AND v_token.total_minted + p_quantity > v_token.max_supply THEN
        RAISE EXCEPTION 'Max supply exceeded for token %', v_token.symbol;
    END IF;

    UPDATE tokens_label
       SET cash_balance = cash_balance - v_total,
           updated_at = NOW()
     WHERE id = p_label_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Label % not found', p_label_id;
    END IF;

    UPDATE tokens_issuer
       SET cash_balance = cash_balance + v_total
     WHERE id = p_issuer_id;

    UPDATE tokens_token
       SET total_minted = total_minted + p_quantity,
           price = p_price_per_unit
     WHERE id = p_token_id;

    INSERT INTO tokens_holding(token_id, label_id, quantity)
    VALUES (p_token_id, p_label_id, p_quantity)
    ON CONFLICT (token_id, label_id) WHERE label_id IS NOT NULL
    DO UPDATE SET quantity = tokens_holding.quantity + EXCLUDED.quantity;

    INSERT INTO tokens_transaction(token_id, tx_type, quantity, price_per_unit, from_name, to_name, created_at)
    SELECT p_token_id, 'ISSUE', p_quantity, p_price_per_unit, i.name, l.name, NOW()
    FROM tokens_issuer i, tokens_label l
    WHERE i.id = p_issuer_id AND l.id = p_label_id;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION sp_label_sell_tokens(
    p_label_id BIGINT,
    p_token_id BIGINT,
    p_investor_id BIGINT,
    p_quantity NUMERIC,
    p_price_per_unit NUMERIC
) RETURNS void AS $$
DECLARE
    v_total NUMERIC := p_quantity * p_price_per_unit;
    v_quantity NUMERIC;
BEGIN
    SELECT quantity INTO v_quantity
    FROM tokens_holding
    WHERE token_id = p_token_id AND label_id = p_label_id
    FOR UPDATE;

    IF v_quantity IS NULL OR v_quantity < p_quantity THEN
        RAISE EXCEPTION 'Label % does not have enough tokens', p_label_id;
    END IF;

    UPDATE tokens_holding
       SET quantity = quantity - p_quantity
     WHERE token_id = p_token_id AND label_id = p_label_id;

    INSERT INTO tokens_holding(token_id, investor_id, quantity)
    VALUES (p_token_id, p_investor_id, p_quantity)
    ON CONFLICT (token_id, investor_id) WHERE investor_id IS NOT NULL
    DO UPDATE SET quantity = tokens_holding.quantity + EXCLUDED.quantity;

    UPDATE tokens_investor
       SET cash_balance = cash_balance - v_total
     WHERE id = p_investor_id;

    UPDATE tokens_label
       SET cash_balance = cash_balance + v_total,
           updated_at = NOW()
     WHERE id = p_label_id;

    INSERT INTO tokens_transaction(token_id, tx_type, quantity, price_per_unit, from_name, to_name, created_at)
    SELECT p_token_id, 'LABEL_TO_INVESTOR', p_quantity, p_price_per_unit, l.name, inv.name, NOW()
    FROM tokens_label l, tokens_investor inv
    WHERE l.id = p_label_id AND inv.id = p_investor_id;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION sp_run_dividend_schedule(p_schedule_id BIGINT) RETURNS void AS $$
DECLARE
    v_schedule tokens_dividendschedule;
    v_token_price NUMERIC;
    v_percent NUMERIC;
    rec RECORD;
    v_amount NUMERIC;
BEGIN
    SELECT * INTO v_schedule FROM tokens_dividendschedule WHERE id = p_schedule_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Dividend schedule % not found', p_schedule_id;
    END IF;
    IF v_schedule.status <> 'PLANNED' THEN
        RAISE EXCEPTION 'Schedule % already processed', p_schedule_id;
    END IF;

    SELECT price INTO v_token_price FROM tokens_token WHERE id = v_schedule.token_id;
    v_percent := v_schedule.percentage / 100.0;

    FOR rec IN
        SELECT investor_id, quantity
        FROM tokens_holding
        WHERE token_id = v_schedule.token_id
          AND investor_id IS NOT NULL
    LOOP
        v_amount := COALESCE(rec.quantity, 0) * v_token_price * v_percent;

        INSERT INTO tokens_dividendpayout(schedule_id, investor_id, holding_quantity, payout_amount, status, created_at, paid_at)
        VALUES (p_schedule_id, rec.investor_id, rec.quantity, v_amount, 'PAID', NOW(), NOW())
        ON CONFLICT (schedule_id, investor_id) DO NOTHING;

        UPDATE tokens_investor
           SET cash_balance = cash_balance + v_amount
         WHERE id = rec.investor_id;
    END LOOP;

    UPDATE tokens_dividendschedule
       SET status = 'EXECUTED',
           executed_at = NOW()
     WHERE id = p_schedule_id;
END;
$$ LANGUAGE plpgsql;

-- =============================================================
-- Reporting views
-- =============================================================
CREATE OR REPLACE VIEW token_performance_view AS
SELECT
    t.id AS token_id,
    t.name AS token_name,
    t.symbol,
    t.price,
    t.total_minted,
    COALESCE(SUM(CASE WHEN h.label_id IS NOT NULL THEN h.quantity ELSE 0 END), 0) AS label_inventory,
    COALESCE(SUM(CASE WHEN h.investor_id IS NOT NULL THEN h.quantity ELSE 0 END), 0) AS investor_inventory,
    COALESCE(SUM(CASE WHEN h.investor_id IS NOT NULL THEN h.quantity ELSE 0 END), 0) * t.price AS investor_market_value
FROM tokens_token t
LEFT JOIN tokens_holding h ON h.token_id = t.id
GROUP BY t.id;

CREATE OR REPLACE VIEW investor_dividend_view AS
SELECT
    inv.id AS investor_id,
    inv.name,
    p.schedule_id,
    sch.token_id,
    tok.symbol,
    SUM(p.payout_amount) AS total_payout
FROM tokens_investor inv
JOIN tokens_dividendpayout p ON p.investor_id = inv.id
JOIN tokens_dividendschedule sch ON sch.id = p.schedule_id
JOIN tokens_token tok ON tok.id = sch.token_id
GROUP BY inv.id, inv.name, p.schedule_id, sch.token_id, tok.symbol;

COMMIT;

-- =============================================================
-- Example execution:
-- psql -U postgres -d tokensdb -f sql/full_postgres_schema.sql
-- =============================================================
