-- =====================================================================================
-- 0146_release_19_0_1: version 19.0.1 (owner, 14 Dec 2026, 15:31: "Its basically working lets do release 19. I want the
--   lab to open form release 19 not main"; D1191): the Lab put right (D1174 to D1189), opened from the release, and the
--   quick test (D1190). Records the version only, so the API (version.toml 19.0.1) and the database agree; the upgrade
--   from 19.0.0 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('19.0.1', '0146_release_19_0_1', 'The Lab put right and opened from the release; the quick test')
ON CONFLICT (version) DO NOTHING;
