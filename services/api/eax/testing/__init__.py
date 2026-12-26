"""The self-test (phase 36.1, D367, D522 to D529): automated tests of the live installation, run in its own fixtures.

Started from System admin > Self-test or `eax test` (all four forms, D331), at once (never scheduled), or in CI; both
use one runner (a container of its own, services/api/Dockerfile.test, started by the operations helper) and one results
store (tests.test_runs, tests.test_results, tests.test_fixtures), so a run started in either place shows in both.

Levels:
  smoke     a few minutes: every test role signs in, every main area answers, the key journeys work once
  detailed  the suites chosen:
              api       every endpoint, with no token and as every role: allowed and refused, never a server error; a
                        model's content refused to someone with no role on it (cross-user)
              ui        the main journeys in a real browser: headless (Chromium in the runner) or watched in the admin's
                        own browser (Self-test > Watch it in this browser)
              db        read-only database checks
              jobs      the job queue: the runner takes jobs, nothing stuck or left by a stopped runner, Cancel,
                        Move and Kill work (on probes rolled back), every scheduled job has its lock (R5.46)
              mcp       the MCP server over HTTP as an AI client calls it: every tool listed, every tool that reads
                        called with the run's data, refusals (no token, read-only, the wrong role), the AI activity log
              security  headers and cookies, the Python dependencies (pip-audit), an OWASP ZAP baseline scan and Trivy
                        image scans (run by the operations helper next to the runner)
              attack    on demand (eax test attack, R8.2): the security suite, then tools that try to break EA Explorer,
                        each brought up to date first: a ZAP full scan, API fuzzing (Schemathesis), Nuclei on every
                        container's port, Semgrep and Gitleaks on the source; a laptop or test installation only
Filters: one role, one API area.

Each run has a guid; everything it needs it makes itself, named self_test_<first 12 of the guid>_<n> (models, a project)
and svc-self-test-<id>-<role> (one service account and one-day token per role), recorded in tests.test_fixtures. It never
changes anything it did not make; standard screens and lists are only read. Its tokens are revoked when it ends. The
fixtures stay until an admin purges them (Self-test > Test fixtures, `eax test --clean`): a hard delete of only what the
run recorded (fixtures.py). The report (HTML and Excel) stays after the purge, marked "fixtures removed".
"""

SUITES = ("api", "api-scenario", "ui", "story", "demos", "tutorials", "db", "jobs", "mcp", "security", "reports", "performance", "attack", "backup", "restore")   # story: one connected story through the screens (D1026); tutorials: the tutorials as a learner does them (D1131, D1133); api-scenario: each screen's calls in order (D1019); reports (R4.1); performance (R5.18); attack (R8.2); backup (R2.45), then restore (R3.8): the last
WEB_SUITES = SUITES[:-1]       # restore runs from the command line only (it stops the services the web runs on)
# run only when asked for by name, never as part of the full test (owner, 15 Nov 2026, 19:22: "I dont want full test to
# run performance test"; R5.29): eax test performance, Performance alone on the Self-test page, and CI's nightly job
ON_DEMAND = ("performance", "attack")    # attack: the attack test (R8.2, eax test attack), an hour or more
FULL_SUITES = tuple(s for s in SUITES if s not in ON_DEMAND)
WEB_FULL_SUITES = tuple(s for s in WEB_SUITES if s not in ON_DEMAND)
