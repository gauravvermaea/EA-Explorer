-- =====================================================================================
-- 0134_release_16_0_0: version 16.0.0, Release 16 (the owner, 3 Dec 2026: "Build the lite mode"): EA Explorer Lite,
--   one person on their own desktop, on localhost only, with no sign-in, its screens frozen where Lite does not offer
--   them, a tray app with its backups, and its own install (D1078 to D1084). Records the version only, so the API
--   (version.toml 16.0.0) and the database agree; the upgrade from 15.0.0 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('16.0.0', '0134_release_16_0_0', 'Release 16: EA Explorer Lite, one person on their own desktop')
ON CONFLICT (version) DO NOTHING;
