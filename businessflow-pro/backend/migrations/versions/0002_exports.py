"""Store retryable report exports and worker heartbeats."""

from alembic import op
from app.db import tables

revision = "0002"
down_revision = "0001"


def upgrade():
    for k in ("exports", "heartbeats"):
        tables[k].create(op.get_bind(), checkfirst=True)


def downgrade():
    raise RuntimeError("Use an isolated restore to revert")
