from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from backend.config import settings

# SQLite 엔진 생성 (check_same_thread=False: FastAPI 멀티스레드 환경 허용)
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)

# 세션 팩토리
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ORM Base 클래스
Base = declarative_base()


def get_db():
    """FastAPI 의존성 주입용 DB 세션 제공자"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
