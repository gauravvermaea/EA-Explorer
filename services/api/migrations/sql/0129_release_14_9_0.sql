-- =====================================================================================
-- 0129_release_14_9_0: version 14.9.0, Release 22 accepted (the owner, 29 Nov 2026, 08:07: "I accept the release 22
--   but can we name it 14.9 so that versions are proper"): upgrading a running installation one release at a time
--   (eax upgrade, the deploy page's Upgrade tile, eax test upgrade). Records the version only, so the API
--   (version.toml 14.9.0) and the database agree; the first database script applied by an upgrade (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('14.9.0', '0129_release_14_9_0', 'Release 22: upgrading a running installation, one release at a time')
ON CONFLICT (version) DO NOTHING;
