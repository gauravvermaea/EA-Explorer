"""Release 19.8, XML exchange (D1255): core.exchange_formats, the custom XML formats Model Admins add (an XSD and two
XSLTs each); no version change.

Revision ID: 0154_r19_8_xml_exchange
Revises: 0152_ea_capability_questions
Create Date: 2026-12-19

The SQL lives in migrations/sql/0154_r19_8_xml_exchange.sql.
"""

from pathlib import Path

from alembic import op

revision = "0154_r19_8_xml_exchange"
down_revision = "0153_tradeoffs"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0154_r19_8_xml_exchange.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DROP TABLE IF EXISTS core.exchange_formats")
