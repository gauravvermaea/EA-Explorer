-- =====================================================================================
-- 0137_release_17_0_0: version 17.0.0, Release 17 (the owner, 7 Dec 2026, 17:40: "I am ready to accept and move
--   on"): the videos on the YouTube channel and linked from the website, and operating models in projects (0136).
--   Records the version only, so the API (version.toml 17.0.0) and the database agree; the upgrade from 16.5.0 runs
--   0136 and this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('17.0.0', '0137_release_17_0_0', 'Release 17: the videos, and operating models in projects')
ON CONFLICT (version) DO NOTHING;
