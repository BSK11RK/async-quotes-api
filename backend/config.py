# 設定
import os
import logging
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(".")

SECRET_KEY = os.getenv("SECRET_KEY", "supersecret123")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./instance/quotes.db")

DATA_DIR = os.path.join(BASE_DIR, "data")
GRAPH_DIR = os.path.join(BASE_DIR, "graphs")
LOG_DIR = os.path.join(BASE_DIR, "logs")
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")

for folder in [DATA_DIR, GRAPH_DIR, LOG_DIR, INSTANCE_DIR]:
    os.makedirs(folder, exist_ok=True)

# ログ設定
LOG_FILE = os.path.join(LOG_DIR, "app.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("quotes_app")