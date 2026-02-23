# DB操作関数
from sqlalchemy.orm import Session
from backend.models import Quote

def get_all_quotes(db: Session):
    return db.query(Quote).all()

def create_quote(db: Session, quote_en: str, quote_ja: str, author: str, tags: str):
    from sqlalchemy.exc import IntegrityError
    q = Quote(quote_en=quote_en, quote_ja=quote_ja, author=author, tags=tags)
    db.add(q)
    try:
        db.commit()
        db.refresh(q)
    except IntegrityError:
        db.rollback()
        q = db.query(Quote).filter_by(quote_en=quote_en).first()
    return q