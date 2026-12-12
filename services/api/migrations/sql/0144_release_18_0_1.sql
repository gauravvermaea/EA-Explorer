-- =====================================================================================
-- 0144_release_18_0_1: version 18.0.1 (owner, 12 Dec 2026, 15:20: "Yes we need 18.0.1"): the setup guide "Host names,
--   DNS and DR" put in the printed guides, the Install guide (03) and Site pairing for hot-standby DR (13) (D1165);
--   installations get the printed guides in the web image, so only a release brings them. Records the version only,
--   so the API (version.toml 18.0.1) and the database agree; the upgrade from 18.0.0 runs this one (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('18.0.1', '0144_release_18_0_1', 'Release 18.0.1: the DNS guide in the printed guides')
ON CONFLICT (version) DO NOTHING;
