-- =====================================================================================
-- 0147_release_19_0_2: version 19.0.2 (owner, 14 Dec 2026, 17:01: "we will have to publish this as Release 19.0.2"; D1192 to D1194):
--   eax upgrade with nothing to type and eax upgrade latest, the upgrade test from the last three releases, the
--   website's Deploy button and the GitHub home page. Records the version only, so the API (version.toml 19.0.2) and the
--   database agree; the upgrade from 19.0.1 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('19.0.2', '0147_release_19_0_2', 'eax upgrade simply and to the latest; the Deploy button')
ON CONFLICT (version) DO NOTHING;
