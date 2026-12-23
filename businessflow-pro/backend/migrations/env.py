from alembic import context
from app.db import engine, meta

with engine.begin() as conn:
    context.configure(connection=conn, target_metadata=meta)
    with context.begin_transaction():
        context.run_migrations()
