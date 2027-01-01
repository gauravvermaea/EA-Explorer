-- =====================================================================================
-- 0161_release_19_6_1: version 19.6.1, the stabilisation release (owner, 28 Dec 2026, 21:14, D1338; accepted 1 Jan
--   2027, 16:21: "ok lets accept this release"; D1392). It carries what was fixed and built after 19.6.0: the database
--   owned by the installer's login (0156, D1274), SR-22 Impact analysis in seconds (0157, D1276), the demos suite
--   (0158, D1286), each sync batch's time-ordered id (0159, D1294) and DR-04 counted once (0160, D1313), with the full
--   tests' fixes (D1271 to D1391). Records the version only, as the newest migration (tools/release.py freeze), so the
--   API (version.toml 19.6.1) and the database agree; the upgrade from 19.6.0 runs 0156 to 0161 (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('19.6.1', '0161_release_19_6_1', 'the stabilisation release: the full tests of 24 Dec 2026 to 1 Jan 2027 put right')
ON CONFLICT (version) DO NOTHING;
