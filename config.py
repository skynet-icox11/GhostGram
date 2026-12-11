from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
DB_PATH = DATA_DIR / "ghostgram.db"
LOG_PATH = LOG_DIR / "activity.log"
HOST = "127.0.0.1"
PORT = 8765
