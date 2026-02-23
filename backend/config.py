# 設定
import os
from dotenv import load_dotenv
import logging

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "supersecret123")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./instance/quotes.db")

# 保存用ディレクトリ
DATA_DIR = os.path.join(os.path.abspath("."), "data")
GRAPH_DIR = os.path.join(os.path.abspath("."), "graphs")
LOG_DIR = os.path.join(os.path.abspath("."), "logs")
INSTANCE_DIR = os.path.join(os.path.abspath("."), "instance")

for folder in [DATA_DIR, GRAPH_DIR, LOG_DIR, INSTANCE_DIR]:
    os.makedirs(folder, exist_ok=True)
    
# ログ設定
LOG_FILE = os.path.join(LOG_DIR, "app.log")
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)