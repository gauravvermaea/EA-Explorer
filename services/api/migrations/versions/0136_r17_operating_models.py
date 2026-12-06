"""Operating models in a project (R17, D1109): operating models, their states, their history and the organisation's
templates.

Revision ID: 0136_r17_operating_models
Revises: 0135_release_16_5_0
Create Date: 2026-12-06

The SQL lives in migrations/sql/0136_r17_operating_models.sql.
"""

from pathlib import Path

from alembic import op

revision = "0136_r17_operating_models"
down_revision = "0135_release_16_5_0"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0136_r17_operating_models.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DROP TABLE IF EXISTS proj.operating_model_events, proj.operating_model_states, proj.operating_model_templates, "
                "proj.operating_models")
