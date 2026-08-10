from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
QDRANT_PATH = BASE_DIR / "qdrant_data"
FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"

load_dotenv(BASE_DIR / ".env")
