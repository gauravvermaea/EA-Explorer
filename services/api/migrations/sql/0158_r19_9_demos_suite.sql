-- =====================================================================================
-- 0158_r19_9_demos_suite: the self-test's demos suite (D1286; owner, 26 Dec 2026, 17:12: "one more type of tests called
-- demo test which run all the demos"). Without it a run with the suite is refused when it is recorded, and its results
-- too, as the tutorials' were before 0141. Constraints only; no logic (D248).
-- =====================================================================================

ALTER TABLE IF EXISTS tests.test_runs DROP CONSTRAINT IF EXISTS test_runs_suites_check;
ALTER TABLE IF EXISTS tests.test_runs ADD CONSTRAINT test_runs_suites_check
    CHECK (suites <@ ARRAY['api', 'api-scenario', 'ui', 'story', 'demos', 'tutorials', 'db', 'jobs', 'mcp', 'security',
                           'reports', 'performance', 'attack', 'backup', 'restore']::text[]
           AND cardinality(suites) > 0);

ALTER TABLE IF EXISTS tests.test_results DROP CONSTRAINT IF EXISTS test_results_suite_check;
ALTER TABLE IF EXISTS tests.test_results ADD CONSTRAINT test_results_suite_check
    CHECK (suite IN ('smoke', 'api', 'api-scenario', 'ui', 'story', 'demos', 'tutorials', 'db', 'jobs', 'mcp', 'security',
                     'reports', 'performance', 'attack', 'backup', 'restore', 'risky', 'replication'));
