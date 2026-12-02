-- =====================================================================================
-- 0133_release_15_0_0: version 15.0.0, Release 15 (the owner, 2 Dec 2026: "I want to ideally close R15 today"):
--   every picture taken again, each guide with its own version, every How do I page with what is on its screen and
--   the developer pages worked through, every report saying how to read it, the deploy project in the install guide,
--   a Features page, the printed guides and the website made again (D1062 to D1069). Records the version only, so
--   the API (version.toml 15.0.0) and the database agree; the upgrade from 14.10.1 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('15.0.0', '0133_release_15_0_0', 'Release 15: the pictures, the guides with their own versions, the documentation in detail')
ON CONFLICT (version) DO NOTHING;
