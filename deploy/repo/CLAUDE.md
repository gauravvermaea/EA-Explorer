# EA Explorer: the deploy repository

Read [AGENTS.md](AGENTS.md) first. In short: everything here is generated from the code repository
({{CODE_REPO}}, the folder EA-Enterpise) by its tools/deploy_repo.py. Change things there, not here.

For Claude picking up the work: read the code repository's `CLAUDE.md`, `claude/continuity.md` (newest hand-over first)
and `docs/handover.md`. A release reaches this repository through `work/release-<version>.ps1` there (for 19.5.0: step 8),
which regenerates it, commits, tags `v<version>` and pushes it. The owner runs git; Claude writes files in the code
repository only.
