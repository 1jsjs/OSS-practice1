from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database.connection import engine, SessionLocal
from backend.database.models import Base
from backend.routers import auth, weather
from backend.services.weather_service import seed_regions


@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작 시 DB 초기화 및 기본 데이터 적재"""
    # 테이블 생성 (없을 경우)
    Base.metadata.create_all(bind=engine)

    # 예보 구역 기본 데이터 적재
    db = SessionLocal()
    try:
        seed_regions(db)
    finally:
        db.close()

    yield
    # 앱 종료 시 정리 작업 (필요 시 추가)


app = FastAPI(
    title="중기예보 지도 API",
    description="공공데이터포털 기상청 중기예보 데이터를 제공하는 REST API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS 설정 (Streamlit 프론트엔드 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(auth.router)
app.include_router(weather.router)


@app.get("/", tags=["상태"])
def health_check():
    """서버 상태 확인"""
    return {"status": "ok", "message": "중기예보 지도 API 서버가 정상 동작 중입니다."}
