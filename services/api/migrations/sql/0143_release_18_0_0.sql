-- =====================================================================================
-- 0143_release_18_0_0: version 18.0.0, Release 18 (owner, 10 Dec 2026, 14:37: "can we call it release 18?"; "Fix the issues we need to mark the external ones as
--   accepted and we check on them every month"; D1138 to D1148: the tutorials done on the screens, the outside
--   findings accepted a month at a time, the images check, Documents' background in the quiet, the first call after
--   a restore, the site sync's failed batches, the lessons' screen names). Records the version only, so the API
--   (version.toml 18.0.0) and the database agree; the upgrade from 17.1.1 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('18.0.0', '0143_release_18_0_0', 'Release 18: what 17.1.1 left open, put right')
ON CONFLICT (version) DO NOTHING;
