# DB操作関数
from sqlalchemy.orm import Session
from backend.models import Quote
from sqlalchemy.exc import IntegrityError
import logging
from backend.config import logger

def get_all_quotes(db: Session):
    # DBから全ての名言を取得
    try:
        return db.query(Quote).all()
    except Exception as e:
        logger.error(f"Failed to fetch quotes: {e}")
        return []

def create_quote(db: Session, quote_en: str, quote_ja: str, author: str, tags: str):
    # DBに名言を追加。重複はスキップ
    q = Quote(quote_en=quote_en, quote_ja=quote_ja, author=author, tags=tags)
    db.add(q)
    try:
        db.commit()
        db.refresh(q)
        logger.info(f"Inserted quote: {quote_en[:30]}...")
    except IntegrityError:
        db.rollback()
        q = db.query(Quote).filter_by(quote_en=quote_en).first()
        logger.warning(f"Duplicate quote skipped: {quote_en[:30]}...")
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to insert quote: {e}")
        q = None
    return q