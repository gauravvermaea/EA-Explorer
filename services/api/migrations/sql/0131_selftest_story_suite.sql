-- =====================================================================================
-- 0131_selftest_story_suite: the self-test's story suite (D1026; owner, 30 Nov 2026, 18:02: "It is part of full
-- test"), and the suites added since 0110 whose constraints were never widened: the API scenarios (D1019) for a run
-- and its results, and the risky and full site replication results (D999). Without it a full run is refused when it
-- is recorded ("A server error (IntegrityError)", as the MCP suite once was). Constraints only; no logic (D248).
-- =====================================================================================

ALTER TABLE IF EXISTS tests.test_runs DROP CONSTRAINT IF EXISTS test_runs_suites_check;
ALTER TABLE IF EXISTS tests.test_runs ADD CONSTRAINT test_runs_suites_check
    CHECK (suites <@ ARRAY['api', 'api-scenario', 'ui', 'story', 'db', 'jobs', 'mcp', 'security', 'reports', 'performance',
                           'attack', 'backup', 'restore']::text[]
           AND cardinality(suites) > 0);

ALTER TABLE IF EXISTS tests.test_results DROP CONSTRAINT IF EXISTS test_results_suite_check;
ALTER TABLE IF EXISTS tests.test_results ADD CONSTRAINT test_results_suite_check
    CHECK (suite IN ('smoke', 'api', 'api-scenario', 'ui', 'story', 'db', 'jobs', 'mcp', 'security', 'reports', 'performance',
                     'attack', 'backup', 'restore', 'risky', 'replication'));
