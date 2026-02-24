# ORMモデル（SQLAlchemy）
from sqlalchemy import Column, Integer, String
from backend.db import Base

class Quote(Base):
    __tablename__ = "quotes"

    id = Column(Integer, primary_key=True, index=True)
    quote_en = Column(String, unique=True, index=True)  # 重複を避ける
    quote_ja = Column(String)
    author = Column(String, index=True)                # 作者で検索しやすく
    tags = Column(String)