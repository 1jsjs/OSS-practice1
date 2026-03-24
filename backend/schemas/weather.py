from datetime import datetime
from pydantic import BaseModel, Field


class ForecastRegionResponse(BaseModel):
    """예보 구역 응답 스키마"""

    id: int
    region_code: str
    region_name: str
    region_type: str
    latitude: float
    longitude: float
    land_region_code: str | None = None

    model_config = {"from_attributes": True}


class MidLandForecastResponse(BaseModel):
    """중기육상예보 응답 스키마"""

    id: int
    region_code: str
    base_time: str
    forecast_day: int
    weather_am: str | None
    weather_pm: str | None
    rain_prob_am: int | None
    rain_prob_pm: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class MidTemperatureForecastResponse(BaseModel):
    """중기기온예보 응답 스키마"""

    id: int
    region_code: str
    base_time: str
    forecast_day: int
    temp_min: int | None
    temp_max: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class RegionForecastSummary(BaseModel):
    """지도 표시용 구역별 예보 요약 스키마"""

    region_code: str
    region_name: str
    region_type: str
    latitude: float
    longitude: float
    land_region_code: str | None = None
    # 가장 빠른 예보일 (D+3) 기준 대표 날씨
    weather_am: str | None = None
    weather_pm: str | None = None
    rain_prob_am: int | None = None
    rain_prob_pm: int | None = None
    temp_min: int | None = None
    temp_max: int | None = None
    # 전체 예보 데이터 (D+3 ~ D+10)
    forecasts: list[dict] = Field(default_factory=list)


class SyncResponse(BaseModel):
    """날씨 데이터 동기화 결과 스키마"""

    status: str
    base_time: str
    land_regions_synced: int
    temp_regions_synced: int
    message: str
