# FastAPI起動ファイル
from fastapi import FastAPI, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from backend.db import Base, engine, SessionLocal
from backend.models import Quote as QuoteModel
from backend.schemas import Quote as QuoteSchema
from backend.auth import create_access_token, verify_token
from backend.scraper import scrape_quotes
from sqlalchemy.orm import Session

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Quotes Scraper API (Safe Async + CRUD)")

security = HTTPBearer()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    return verify_token(credentials.credentials)

@app.post("/token")
def login():
    token = create_access_token({"sub": "user"})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/scrape")
async def scrape_endpoint(user=Depends(get_current_user)):
    count = await scrape_quotes()
    return {"inserted": count}

@app.get("/quotes", response_model=list[QuoteSchema])
def get_quotes(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(QuoteModel).all()