-- =====================================================================================
-- 0130_release_14_10_0: version 14.10.0, Release 14.10 accepted (the owner, 29 Nov 2026, 10:14: "ok I am accepting
--   the cloud deployments. Please provide a release"): EA Explorer on AWS and Azure as native containers (./eax-cloud,
--   eax test --url, the deploy page's AWS and Azure tile). Deployment scripts only (D995). Records the version only, so
--   the API (version.toml 14.10.0) and the database agree; the upgrade from 14.9.0 runs it (D982). Rows only.
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('14.10.0', '0130_release_14_10_0', 'Release 14.10: AWS and Azure as native containers')
ON CONFLICT (version) DO NOTHING;
