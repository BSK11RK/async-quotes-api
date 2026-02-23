# ORMモデル（SQLAlchemy）
from sqlalchemy import Column, Integer, String
from backend.db import Base

class Quote(Base):
    __tablename__ = "quotes"
    id = Column(Integer, primary_key=True, index=True)
    quote_en = Column(String, unique=True, index=True)
    quote_ja = Column(String)
    author = Column(String)
    tags = Column(String)