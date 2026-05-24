import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = Path(os.environ.get("DATABASE_PATH", BASE_DIR / "local_data.sqlite3"))
SECRET_KEY = os.environ.get("SECRET_KEY", "local-dev-change-me")
