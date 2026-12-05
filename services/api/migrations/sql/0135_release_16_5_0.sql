-- =====================================================================================
-- 0135_release_16_5_0: version 16.5.0, Release 16.5 (the owner, 3 Dec 2026: "I need a 16.5 where I will test
--   everything"): the whole product tested, the full EA Explorer and Lite, and what the full tests of 3, 4 and 5 Dec
--   2026 found put right (D1096 to D1100). Records the version only, so the API (version.toml 16.5.0) and the
--   database agree; the upgrade from 16.0.0 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('16.5.0', '0135_release_16_5_0', 'Release 16.5: testing everything, what the full tests found put right')
ON CONFLICT (version) DO NOTHING;
