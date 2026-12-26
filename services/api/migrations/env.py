"""Alembic environment: migrations run against the repository database as its owner, the installer's login, once it owns
the database (eax/db_owner.py, D1274); before that (no superuser to hand it over), as the application's login."""

from alembic import context
from sqlalchemy import create_engine

from eax.config import get_settings


def _url() -> str:
    from eax import db_owner
    settings = get_settings()
    return settings.migrator_sqlalchemy_url if db_owner.split() else settings.sqlalchemy_url


config = context.config
if config.config_file_name is not None:
    from logging.config import fileConfig

    fileConfig(config.config_file_name)


def run_migrations_online() -> None:
    engine = create_engine(_url())
    with engine.connect() as connection:
        context.configure(connection=connection, version_table_schema="public")
        with context.begin_transaction():
            context.run_migrations()


def run_migrations_offline() -> None:
    context.configure(url=_url(), literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
