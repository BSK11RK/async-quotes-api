# Pydanticスキーマ
from pydantic import BaseModel

class QuoteBase(BaseModel):
    quote_en: str
    quote_ja: str
    author: str
    tags: str

class QuoteCreate(QuoteBase):
    pass

class Quote(QuoteBase):
    id: int
    class Config:
        from_attributes = True