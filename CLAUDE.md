# EA Explorer

New to this project, or on another account? Read [claude/continuity.md](claude/continuity.md) first: how the
owner works with Claude and where the work stands (D1125).

Read [AGENTS.md](AGENTS.md) before doing anything: how the owner works (write code only, never
install or run things for him, build only when asked, always a clean rebuild), the rules the product
keeps, and the state of each build phase.

Then run `eax dev check` and read [docs/handover.md](docs/handover.md) (the state of the work; update it at the end of
every session). Then, as needed:
- [docs/functional-description.md](docs/functional-description.md): what each part does and where it lives.
- [docs/architecture.md](docs/architecture.md): containers, code layout, the pattern for a feature,
  how to build and test.
- [docs/database.md](docs/database.md): the repository database.
- [docs/decisions.md](docs/decisions.md): every decision (D1 onwards).
- [docs/todo.md](docs/todo.md): open items and decisions waiting.
- `docs/phase-N.md`: what each phase delivered, its demo and checks.
