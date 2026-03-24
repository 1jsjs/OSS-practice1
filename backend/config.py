import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# 프로젝트 루트의 .env 파일 로드
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))


class Settings(BaseSettings):
    # 기상청 공공데이터포털 API 키
    WEATHER_API_KEY: str = ""
    # JWT 서명 시크릿 키
    SECRET_KEY: str = "change-this-secret-key-in-production"
    # JWT 알고리즘
    ALGORITHM: str = "HS256"
    # 액세스 토큰 만료 시간 (분)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    # SQLite DB 파일 경로
    DATABASE_URL: str = "sqlite:///./weather_forecast.db"
    # 기상청 중기예보 API 기본 URL
    WEATHER_API_BASE_URL: str = "https://apis.data.go.kr/1360000/MidFcstInfoService"

    model_config = {
        "env_file": "../.env",
        "env_file_encoding": "utf-8",
        "extra": "allow",
    }


settings = Settings()
