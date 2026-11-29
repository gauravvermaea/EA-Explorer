-- =====================================================================================
-- 0130_release_14_10_0: version 14.10.0, Release 14.10 accepted (the owner, 29 Nov 2026, 10:14: "ok I am accepting
--   the cloud deployments. Please provide a release"): EA Explorer on AWS and Azure as native containers (./eax-cloud,
--   eax test --url, the deploy page's AWS and Azure tile). Deployment scripts only (D995). Records the version, so
--   the API (version.toml 14.10.0) and the database agree; the upgrade from 14.9.0 runs it (D982). With it, the manual
--   tests' results (owner, 29 Nov 2026, 11:46: "add ability to download these test and record results on the platform
--   itself"): each result a person records for a step of the manual test pack (manual-tests/cases.json), its history
--   kept, read on System admin > Self-test > Manual tests (eax/testing/manual.py). A table and rows; no logic (D248).
-- =====================================================================================

INSERT INTO core.schema_versions (version, migration, description) VALUES
    ('14.10.0', '0130_release_14_10_0', 'Release 14.10: AWS and Azure as native containers')
ON CONFLICT (version) DO NOTHING;

CREATE TABLE IF NOT EXISTS tests.manual_results (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    case_id    text NOT NULL CHECK (case_id ~ '^[0-9]{2}-[0-9]{2}$'),          -- the step's id in cases.json: 03-02
    result     text NOT NULL CHECK (result IN ('Pass', 'Fail', 'Blocked', 'Not run')),
    notes      text NOT NULL DEFAULT '' CHECK (length(notes) <= 4000),
    tested_by  text NOT NULL DEFAULT '' CHECK (length(tested_by) <= 200),
    tested_at  timestamptz NOT NULL DEFAULT now(),
    version    text NOT NULL DEFAULT '' CHECK (length(version) <= 40)       -- the release it was tested on
);
CREATE INDEX IF NOT EXISTS manual_results_case_idx ON tests.manual_results (case_id, tested_at DESC);

COMMENT ON TABLE tests.manual_results IS 'Each result recorded for a step of the manual test pack, the newest first (owner, 29 Nov 2026)';
