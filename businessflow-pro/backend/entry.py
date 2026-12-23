"""Compose entrypoint. Entrypoint also wraps explicit administrative CLI tasks."""

from pathlib import Path
import sys, os, subprocess
from urllib.parse import quote

for env, name in [("SECRET_KEY", "secret"), ("POSTGRES_PASSWORD", "dbpass")]:
    if not os.getenv(env):
        os.environ[env] = Path("/run/flow", name).read_text().strip()
if not os.getenv("DATABASE_URL"):
    os.environ["DATABASE_URL"] = (
        "postgresql+psycopg://flow:"
        + quote(os.environ["POSTGRES_PASSWORD"], safe="")
        + "@db:5432/businessflow"
    )
if sys.argv[1:4] == ["python", "-m", "uvicorn"]:
    subprocess.run(["alembic", "upgrade", "head"], check=True)
os.execvp(sys.argv[1], sys.argv[1:])
