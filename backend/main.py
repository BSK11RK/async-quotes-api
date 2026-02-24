from fastapi import FastAPI, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from backend.db import Base, engine, SessionLocal
from backend.models import Quote as QuoteModel
from backend.schemas import Quote as QuoteSchema
from backend.auth import create_access_token, verify_token
from backend.scraper import scrape_quotes
from backend.config import logger

# DBテーブル作成
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Quotes Scraper API (Async + Parallel + Logging)")

# JWT用
security = HTTPBearer()

# DBセッション
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# JWT認証チェック
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    return verify_token(token)

# トークン取得
@app.post("/token")
def login():
    logger.info("Token issued")
    token = create_access_token({"sub": "user"})
    return {"access_token": token, "token_type": "bearer"}

# スクレイピング実行
@app.get("/scrape")
async def scrape_endpoint(user=Depends(get_current_user)):
    logger.info("Scrape endpoint called")
    inserted = await scrape_quotes(max_pages=10)
    return {"inserted": inserted}

# 全件取得API
@app.get("/quotes", response_model=list[QuoteSchema])
def get_quotes(db: Session = Depends(get_db), user=Depends(get_current_user)):
    logger.info("Quotes fetched")
    return db.query(QuoteModel).all()