-- =====================================================================================
-- 0145_release_19_0_0: version 19.0.0, Release 19 (owner, 13 Dec 2026, 12:00: "Please build the entire Release 19"; D1170, D1171:
--   the Lab, EA Explorer Lite in a GitHub Codespace launched from the website). Records the version only, so the API
--   (version.toml 19.0.0) and the database agree; the upgrade from 18.0.1 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('19.0.0', '0145_release_19_0_0', 'Release 19: the Lab, EA Explorer to try in the browser')
ON CONFLICT (version) DO NOTHING;
