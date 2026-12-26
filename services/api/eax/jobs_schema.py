"""Create the Procrastinate tables in the "jobs" schema the first time (used by the entrypoint): as the repository
database's owner, the installer's login, once it owns the database (D1274), since the application's login creates
nothing; before that, as the application's login."""

from __future__ import annotations

import psycopg

from .config import get_settings


def main() -> None:
    """Makes the job queue's tables (procrastinate's schema) when they are not there."""
    settings = get_settings()
    with psycopg.connect(settings.libpq_conninfo) as conn:
        exists = conn.execute("SELECT to_regclass('jobs.procrastinate_jobs')").fetchone()[0]
    if exists:
        print("EA Explorer: job queue schema already present")
        return
    from . import db_owner
    owned = db_owner.split()
    if owned:
        from procrastinate import App, PsycopgConnector
        app = App(connector=PsycopgConnector(conninfo=settings.migrator_conninfo,
                                             kwargs={"options": "-c search_path=jobs,public"}))
    else:
        from .jobs import app

    with app.open():
        app.schema_manager.apply_schema()
    print("EA Explorer: job queue schema created" + (" (owned by the installer's login)" if owned else ""))


if __name__ == "__main__":
    main()                         # ending normally is exit code 0
