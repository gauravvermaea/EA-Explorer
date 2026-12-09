-- =====================================================================================
-- 0142_release_17_1_1: version 17.1.1 (owner, 9 Dec 2026: the Tutorials tab on the Self-test page, filmed only when
--   asked, D1133; the full test put right, D1134: 0141 lets the database take the tutorials suite). Records the
--   version only, so the API (version.toml 17.1.1) and the database agree; the upgrade from 17.1.0 runs 0141 and this
--   one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('17.1.1', '0142_release_17_1_1', 'Release 17.1.1: the Tutorials tab, the full test put right')
ON CONFLICT (version) DO NOTHING;
