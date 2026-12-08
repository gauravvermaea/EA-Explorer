-- =====================================================================================
-- 0140_release_17_1_0: version 17.1.0 (owner, 8 Dec 2026: the tutorials, D1127 to D1130: 80 lessons in 14 paths,
--   shown in the website's and Documentation's Tutorials section). Records the version only, so the API (version.toml
--   17.1.0) and the database agree; the upgrade from 17.0.2 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('17.1.0', '0140_release_17_1_0', 'Release 17.1.0: the tutorials')
ON CONFLICT (version) DO NOTHING;
