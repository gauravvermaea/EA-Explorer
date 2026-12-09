-- =====================================================================================
-- 0141_selftest_tutorials_suite: the self-test's tutorials suite (D1131; a suite of its own since D1133, with its tab
-- on the Self-test page). Without it a run with the suite is refused when it is recorded, and its results too: the
-- full test of 9 Dec 2026 stopped 18 seconds in ("ops /app/ops.py test ended with exit 1"), as the story's did before
-- 0131. Constraints only; no logic (D248).
-- =====================================================================================

ALTER TABLE IF EXISTS tests.test_runs DROP CONSTRAINT IF EXISTS test_runs_suites_check;
ALTER TABLE IF EXISTS tests.test_runs ADD CONSTRAINT test_runs_suites_check
    CHECK (suites <@ ARRAY['api', 'api-scenario', 'ui', 'story', 'tutorials', 'db', 'jobs', 'mcp', 'security', 'reports',
                           'performance', 'attack', 'backup', 'restore']::text[]
           AND cardinality(suites) > 0);

ALTER TABLE IF EXISTS tests.test_results DROP CONSTRAINT IF EXISTS test_results_suite_check;
ALTER TABLE IF EXISTS tests.test_results ADD CONSTRAINT test_results_suite_check
    CHECK (suite IN ('smoke', 'api', 'api-scenario', 'ui', 'story', 'tutorials', 'db', 'jobs', 'mcp', 'security', 'reports',
                     'performance', 'attack', 'backup', 'restore', 'risky', 'replication'));
