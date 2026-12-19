-- =====================================================================================
-- 0151_release_19_5_0: version 19.5.0, recorded again as the newest migration (owner, 19 Dec 2026, 14:30: "I want to
--   publish 19.5 then do another test it agan if anything fails we fix them in 19.6"). 0149 (virus scans, D1236) and
--   0150 (the 19.7 roles, D1247) were added after 0148_release_19_5_0 and go out in 19.5.0, so this one closes the
--   release (tools/release.py freeze: the newest migration is the release's own). Records the version only. Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('19.5.0', '0151_release_19_5_0', 'release packs; eax update on Windows; the lifecycle test; virus scans; the roles')
ON CONFLICT (version) DO UPDATE SET migration = EXCLUDED.migration, description = EXCLUDED.description;
