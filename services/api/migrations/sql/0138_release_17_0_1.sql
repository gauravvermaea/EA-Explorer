-- =====================================================================================
-- 0138_release_17_0_1: version 17.0.1 (owner, 7 Dec 2026, 18:16: an industry pack's model put in the library when
--   the pack is installed from GitHub, D1119; and what the owner's testing round finds). Records the version only, so
--   the API (version.toml 17.0.1) and the database agree; the upgrade from 17.0.0 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('17.0.1', '0138_release_17_0_1', 'Release 17.0.1: industry pack models from GitHub')
ON CONFLICT (version) DO NOTHING;
