-- =====================================================================================
-- 0155_release_19_6_0: version 19.6.0 (owner, 22 Dec 2026, 18:36: "write the script for pushing next release";
--   asked, answered: the version 19.6.0, tagged now and what the full test finds fixed in the next one; D1266). It
--   carries what was built after 19.5.0: the 19.6 tests and the full tests' fixes (D1248 to D1261), the EA capability
--   key questions (0152, D1262), architecture trade-offs (0153, D1263), the security fixes (D1264) and XML exchange
--   (0154, D1255). Records the version only, as the newest migration (tools/release.py freeze), so the API (version.toml
--   19.6.0) and the database agree; the upgrade from 19.5.0 runs 0152 to 0155 (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('19.6.0', '0155_release_19_6_0', 'the 19.6 tests; EA capability key questions; trade-offs; XML exchange; security fixes')
ON CONFLICT (version) DO NOTHING;
