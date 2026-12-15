-- =====================================================================================
-- 0148_release_19_5_0: version 19.5.0 (owner, 14 Dec 2026, 21:55: "Please make a release 19.5 for all these things we
--   discussed"; 15 Dec 2026, 09:10: "Fix all the known bugs / Add the new tests from 19.5"; D1196 to D1198): release
--   packs (install and upgrade with no internet), eax update on Windows, the test runner on a release installation, and
--   the lifecycle test. Records the version only, so the API (version.toml 19.5.0) and the database agree; the upgrade
--   from 19.0.2 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('19.5.0', '0148_release_19_5_0', 'release packs; eax update on Windows; the lifecycle test')
ON CONFLICT (version) DO NOTHING;
