-- Create audit table
CREATE TABLE IF NOT EXISTS audit_log (
  id bigserial PRIMARY KEY,
  username text,
  action text,
  table_name text,
  row_id text,
  changed_at timestamptz DEFAULT now(),
  before_data jsonb,
  after_data jsonb
);

-- Audit function (generic)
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

-- Create triggers for key tables (tokens_token, tokens_holding, tokens_transaction, tokens_pricehistory)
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

-- Note: reverse (dropping triggers/function/table) is handled in migration reverse_sql
