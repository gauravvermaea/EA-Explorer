-- =====================================================================================
-- 0139_release_17_0_2: version 17.0.2 (owner, 8 Dec 2026: the documentation made again, D1124: every picture taken
--   again, the six How do I pages on deliveries and loads on their own screen, the printed guides made again).
--   Records the version only, so the API (version.toml 17.0.2) and the database agree; the upgrade from 17.0.1 runs
--   this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('17.0.2', '0139_release_17_0_2', 'Release 17.0.2: the documentation made again')
ON CONFLICT (version) DO NOTHING;
