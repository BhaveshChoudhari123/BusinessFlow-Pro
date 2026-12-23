"""Initial BusinessFlow schema. Keep this revision pinned when extending the schema."""

from alembic import op
from app.db import meta

revision = "0001"
down_revision = None


def upgrade():
    meta.create_all(
        op.get_bind(),
        tables=[
            t for t in meta.sorted_tables if t.name not in ("exports", "heartbeats")
        ],
    )


def downgrade():
    raise RuntimeError("Restore a backup to roll back the baseline")
