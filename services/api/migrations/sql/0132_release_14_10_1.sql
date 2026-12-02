-- =====================================================================================
-- 0132_release_14_10_1: version 14.10.1, Release 14.10's testing fixes accepted (the owner, 2 Dec 2026, 11:53: "Lets
--   accept this release and publish it"): what the full tests of 29 Nov to 1 Dec 2026 found, put right (D998 to
--   D1058), with the self-test's story and API scenario suites (migration 0131). Records the version only, so the API
--   (version.toml 14.10.1) and the database agree; the upgrade from 14.10.0 runs 0131 and this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('14.10.1', '0132_release_14_10_1', 'Release 14.10.1: what the full tests found, put right; the story and API scenario suites')
ON CONFLICT (version) DO NOTHING;
