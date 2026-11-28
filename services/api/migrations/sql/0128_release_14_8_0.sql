-- =====================================================================================
-- 0128_release_14_8_0: version 14.8.0, Releases 14.6, 14.7 and 14.8 accepted (the owner, 28 Nov 2026, 22:38: "Lets
--   accept 14.6, 7 and 8"): ArchiMate's domain inside too with each item's ArchiMate version (14.6), Monte Carlo
--   simulation (14.7), the published images and the deploy repository (14.8). Records the version only, so the API
--   (version.toml 14.8.0) and the database agree. Rows only (D248).
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('14.8.0', '0128_release_14_8_0', 'Releases 14.6 to 14.8: the domain inside, Monte Carlo, the published images and the deploy repository')
ON CONFLICT (version) DO NOTHING;
