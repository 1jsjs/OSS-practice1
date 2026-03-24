from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from backend.database.connection import Base


class User(Base):
    """사용자 계정 테이블"""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="로그인 아이디 (유일)",
    )
    email = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
        comment="이메일 (유일)",
    )
    hashed_password = Column(String(255), nullable=False, comment="bcrypt 해시 비밀번호")
    is_active = Column(Boolean, default=True, nullable=False, comment="계정 활성화 여부")
    created_at = Column(
        DateTime, default=datetime.utcnow, nullable=False, comment="계정 생성일시"
    )
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="최종 수정일시",
    )

    __table_args__ = (
        CheckConstraint("length(username) >= 2", name="ck_users_username_min_len"),
        CheckConstraint("length(email) >= 5", name="ck_users_email_min_len"),
    )


class ForecastRegion(Base):
    """예보 구역 정보 테이블 (육상/기온 구역)"""

    __tablename__ = "forecast_regions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    region_code = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
        comment="예보구역코드 (예: 11B00000)",
    )
    region_name = Column(String(100), nullable=False, comment="예보구역명")
    region_type = Column(
        String(10),
        nullable=False,
        comment="구역 유형: land(육상예보) / temp(기온예보)",
    )
    latitude = Column(Float, nullable=False, comment="위도 (지도 표시용)")
    longitude = Column(Float, nullable=False, comment="경도 (지도 표시용)")
    # 기온 예보 구역의 경우, 대응하는 육상 예보 구역 코드 참조
    land_region_code = Column(
        String(20),
        nullable=True,
        comment="연계 육상예보구역코드 (기온구역일 때만 사용)",
    )

    land_forecasts = relationship(
        "MidLandForecast", back_populates="region", cascade="all, delete-orphan"
    )
    temp_forecasts = relationship(
        "MidTemperatureForecast", back_populates="region", cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint(
            "region_type IN ('land', 'temp')", name="ck_forecast_regions_type"
        ),
    )


class MidLandForecast(Base):
    """중기육상예보 테이블 (강수확률, 날씨상태)"""

    __tablename__ = "mid_land_forecast"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    region_code = Column(
        String(20),
        ForeignKey("forecast_regions.region_code", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="육상예보구역코드",
    )
    base_time = Column(
        String(12),
        nullable=False,
        index=True,
        comment="발표시각 (형식: YYYYMMDDHHMI, 예: 202403240600)",
    )
    forecast_day = Column(
        Integer,
        nullable=False,
        comment="예보일 (발표일 기준 D+3 ~ D+10)",
    )
    weather_am = Column(String(50), nullable=True, comment="오전 날씨 (예: 맑음)")
    weather_pm = Column(String(50), nullable=True, comment="오후 날씨 (예: 구름많음)")
    rain_prob_am = Column(Integer, nullable=True, comment="오전 강수확률 (%)")
    rain_prob_pm = Column(Integer, nullable=True, comment="오후 강수확률 (%)")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="적재일시")

    region = relationship("ForecastRegion", back_populates="land_forecasts")

    __table_args__ = (
        UniqueConstraint(
            "region_code",
            "base_time",
            "forecast_day",
            name="uq_mid_land_forecast",
        ),
        CheckConstraint("forecast_day >= 3 AND forecast_day <= 10", name="ck_mid_land_forecast_day"),
        CheckConstraint(
            "rain_prob_am IS NULL OR (rain_prob_am >= 0 AND rain_prob_am <= 100)",
            name="ck_mid_land_rain_am",
        ),
        CheckConstraint(
            "rain_prob_pm IS NULL OR (rain_prob_pm >= 0 AND rain_prob_pm <= 100)",
            name="ck_mid_land_rain_pm",
        ),
    )


class MidTemperatureForecast(Base):
    """중기기온예보 테이블 (최저/최고기온)"""

    __tablename__ = "mid_temperature_forecast"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    region_code = Column(
        String(20),
        ForeignKey("forecast_regions.region_code", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="기온예보구역코드",
    )
    base_time = Column(
        String(12),
        nullable=False,
        index=True,
        comment="발표시각 (형식: YYYYMMDDHHMI)",
    )
    forecast_day = Column(
        Integer,
        nullable=False,
        comment="예보일 (발표일 기준 D+3 ~ D+10)",
    )
    temp_min = Column(Integer, nullable=True, comment="최저기온 (°C)")
    temp_max = Column(Integer, nullable=True, comment="최고기온 (°C)")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="적재일시")

    region = relationship("ForecastRegion", back_populates="temp_forecasts")

    __table_args__ = (
        UniqueConstraint(
            "region_code",
            "base_time",
            "forecast_day",
            name="uq_mid_temp_forecast",
        ),
        CheckConstraint("forecast_day >= 3 AND forecast_day <= 10", name="ck_mid_temp_forecast_day"),
        CheckConstraint(
            "temp_min IS NULL OR temp_max IS NULL OR temp_min <= temp_max",
            name="ck_mid_temp_min_max",
        ),
    )
