# Testing a deployment

> **Giving eax a command.** eax runs in its own container. From EA Explorer's folder, log into it first:
> `./eax shell` (the prompt says `eax:`; `exit` leaves), then type the commands below, as `eax <command>`.
> One command without logging in: `./eax <command>`. On Windows, eax's container does not run yet: in PowerShell in
> the folder, `.\eax.cmd <command>` instead.

| Test | Command | Takes |
|---|---|---|
| Smoke | `eax test smoke` | minutes |
| Full: every screen, the API, security, reports, backups and restores, the DR drill | `eax test full` | hours |
| The backup and restore cases (models, projects, scheduled backups) | `eax test backup-cases` | 20 to 40 minutes |
| The whole-installation backup and restore | `eax test backup-restore` | about an hour; locks people out while each restore runs |
| Every eax command that is safe to run | `eax test commands` | minutes |

The test runner's image (about 1.5 GB) is pulled the first time a test runs. On an installation made from this
repository, the full test leaves out what needs the source code (the developer check, SonarQube) and says so. Each run's
report: Self-test in the screens, and `work/tests/`.

From Jenkins: the same tests are pipelines (guides/jenkins.md). From the deploy page: the "Test a deployment" tab writes
a script that runs them here or on a remote server over SSH, or starts the Jenkins pipeline.
