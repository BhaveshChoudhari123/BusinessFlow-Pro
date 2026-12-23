"""Use a fresh database only. No production drop or reset."""

import os
import pathlib
import tempfile

_tmp = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = os.getenv(
    "TEST_DATABASE_URL", "sqlite:///" + str(pathlib.Path(_tmp.name) / "qa.db")
)
os.environ["APP_ENV"] = "development"
os.environ["RATE_LIMIT_AUTH"] = "5000"
os.environ["RATE_LIMIT"] = "5000"
os.environ["AI_PROVIDER"] = "builtin"
from app.db import engine, meta

meta.create_all(engine)
