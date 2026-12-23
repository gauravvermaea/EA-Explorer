-- =====================================================================================
-- 0154_r19_8_xml_exchange: the custom XML formats (Release 19.8, D1255; owner, 19 Dec 2026: "model admins work
--   on and yes XSD and 2 xslt's"). Each: a code, a name, the namespace its files use (how an upload is recognised),
--   its XSD and its two XSLTs (into EA Explorer's XML, eax-model/1, and out of it). The built-in formats are files
--   in the code (eax/exchange_formats), never rows. Removing one keeps its row (is_deleted).
--   Tables only; the rules are in eax/xml_exchange.py (D248).
-- =====================================================================================

CREATE TABLE IF NOT EXISTS core.exchange_formats (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guid        uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    code        text NOT NULL CHECK (code ~ '^[a-z][a-z0-9-]{1,39}$'),
    name        text NOT NULL,
    description text NOT NULL DEFAULT '',
    namespace   text NOT NULL,
    xsd         text NOT NULL,
    to_eax      text NOT NULL,
    from_eax    text NOT NULL,
    is_deleted  boolean NOT NULL DEFAULT false,
    created_by  text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS exchange_formats_code ON core.exchange_formats (code) WHERE NOT is_deleted;
CREATE UNIQUE INDEX IF NOT EXISTS exchange_formats_namespace ON core.exchange_formats (namespace) WHERE NOT is_deleted;

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'eax_app') THEN
        GRANT SELECT, INSERT, UPDATE ON core.exchange_formats TO eax_app;
    END IF;
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'eax_migrator') THEN
        GRANT SELECT, INSERT, UPDATE, DELETE ON core.exchange_formats TO eax_migrator;
    END IF;
END;
$$;
