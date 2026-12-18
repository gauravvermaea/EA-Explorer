-- =====================================================================================
-- 0149_virus_scans: virus scanning of every upload (D1236; owner, 18 Dec 2026, 19:31 to 19:34). Each file ClamAV
--   checked, and each document file kept while scanning was off: its Documents id (none for a delivery, an attachment
--   or a backup), its name, its SHA-256, the result (clean, infected, not scanned), the virus's name and ClamAV's
--   version. The file screens show "Scanned by ClamAV" on a document whose newest row is clean (eax/antivirus.py).
--   Tables only; no logic (D248).
-- =====================================================================================

CREATE TABLE IF NOT EXISTS core.file_scans (
    id                bigserial PRIMARY KEY,
    mayan_document_id integer,
    file_name         text NOT NULL DEFAULT '',
    sha256            text NOT NULL DEFAULT '',
    result            text NOT NULL CHECK (result IN ('clean', 'infected', 'not scanned')),
    virus             text,
    engine            text NOT NULL DEFAULT '',
    scanned_at        timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS file_scans_document ON core.file_scans (mayan_document_id, id DESC);

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'eax_app') THEN
        GRANT SELECT, INSERT, UPDATE, DELETE ON core.file_scans TO eax_app;
        GRANT USAGE, SELECT ON SEQUENCE core.file_scans_id_seq TO eax_app;
    END IF;
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'eax_migrator') THEN
        GRANT SELECT, INSERT, UPDATE, DELETE ON core.file_scans TO eax_migrator;
        GRANT USAGE, SELECT ON SEQUENCE core.file_scans_id_seq TO eax_migrator;
    END IF;
END;
$$;
