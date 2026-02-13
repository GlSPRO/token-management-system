-- Stored procedures and reporting views for business operations.

CREATE OR REPLACE FUNCTION sp_issue_tokens(
    p_issuer_id bigint,
    p_token_id bigint,
    p_label_id bigint,
    p_quantity numeric,
    p_price_per_unit numeric
) RETURNS void AS $$
DECLARE
    v_token tokens_token;
    v_total numeric := p_quantity * p_price_per_unit;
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
       SET cash_balance = cash_balance - v_total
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
    ON CONFLICT (token_id, label_id) DO UPDATE
        SET quantity = tokens_holding.quantity + EXCLUDED.quantity;

    INSERT INTO tokens_transaction(token_id, tx_type, quantity, price_per_unit, from_name, to_name, created_at)
    SELECT p_token_id, 'ISSUE', p_quantity, p_price_per_unit, i.name, l.name, now()
    FROM tokens_issuer i, tokens_label l
    WHERE i.id = p_issuer_id AND l.id = p_label_id;
END;
$$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION sp_label_sell_tokens(
    p_label_id bigint,
    p_token_id bigint,
    p_investor_id bigint,
    p_quantity numeric,
    p_price_per_unit numeric
) RETURNS void AS $$
DECLARE
    v_total numeric := p_quantity * p_price_per_unit;
    v_quantity numeric;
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
    ON CONFLICT (token_id, investor_id) DO UPDATE
        SET quantity = tokens_holding.quantity + EXCLUDED.quantity;

    UPDATE tokens_investor
       SET cash_balance = cash_balance - v_total
     WHERE id = p_investor_id;

    UPDATE tokens_label
       SET cash_balance = cash_balance + v_total
     WHERE id = p_label_id;

    INSERT INTO tokens_transaction(token_id, tx_type, quantity, price_per_unit, from_name, to_name, created_at)
    SELECT p_token_id, 'LABEL_TO_INVESTOR', p_quantity, p_price_per_unit, l.name, inv.name, now()
    FROM tokens_label l, tokens_investor inv
    WHERE l.id = p_label_id AND inv.id = p_investor_id;
END;
$$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION sp_run_dividend_schedule(p_schedule_id bigint) RETURNS void AS $$
DECLARE
    v_schedule tokens_dividendschedule;
    v_token_price numeric;
    v_percent numeric;
    rec record;
    v_amount numeric;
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

        INSERT INTO tokens_dividendpayout(schedule_id, investor_id, holding_quantity, payout_amount, status, created_at)
        VALUES (p_schedule_id, rec.investor_id, rec.quantity, v_amount, 'PAID', now())
        ON CONFLICT (schedule_id, investor_id) DO NOTHING;

        UPDATE tokens_investor
           SET cash_balance = cash_balance + v_amount
         WHERE id = rec.investor_id;
    END LOOP;

    UPDATE tokens_dividendschedule
       SET status = 'EXECUTED',
           executed_at = now()
     WHERE id = p_schedule_id;
END;
$$ LANGUAGE plpgsql;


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
