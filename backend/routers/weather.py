from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.crud import weather as weather_crud
from backend.database.connection import get_db
from backend.routers.auth import get_current_user
from backend.schemas.weather import (
    ForecastRegionResponse,
    MidLandForecastResponse,
    MidTemperatureForecastResponse,
    RegionForecastSummary,
    SyncResponse,
)
from backend.services import weather_service

router = APIRouter(prefix="/weather", tags=["날씨예보"])


@router.post("/sync", response_model=SyncResponse)
def sync_weather(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """기상청 API에서 최신 예보 데이터를 받아 DB에 저장 (인증 필요)"""
    try:
        result = weather_service.sync_all_forecasts(db)
        return SyncResponse(
            status=result["status"],
            base_time=result["base_time"],
            land_regions_synced=result["land_regions_synced"],
            temp_regions_synced=result["temp_regions_synced"],
            message=result["message"],
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"데이터 동기화 실패: {str(e)}",
        )


@router.get("/regions", response_model=list[ForecastRegionResponse])
def get_regions(
    region_type: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """예보 구역 목록 조회 (region_type: land / temp / None=전체)"""
    if region_type:
        if region_type not in ("land", "temp"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="region_type은 'land' 또는 'temp'만 허용됩니다.",
            )
        return weather_crud.get_regions_by_type(db, region_type)
    return weather_crud.get_all_regions(db)


@router.get("/forecast/land/{region_code}", response_model=list[MidLandForecastResponse])
def get_land_forecast(
    region_code: str,
    base_time: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """구역별 중기육상예보 조회 (D+3 ~ D+10)"""
    region = weather_crud.get_region_by_code(db, region_code)
    if not region:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"예보 구역을 찾을 수 없습니다: {region_code}",
        )

    forecasts = weather_crud.get_land_forecasts_by_region(db, region_code, base_time)
    if not forecasts:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="해당 구역의 예보 데이터가 없습니다. 먼저 /weather/sync를 실행하세요.",
        )
    return forecasts


@router.get("/forecast/temperature/{region_code}", response_model=list[MidTemperatureForecastResponse])
def get_temperature_forecast(
    region_code: str,
    base_time: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """구역별 중기기온예보 조회 (D+3 ~ D+10)"""
    region = weather_crud.get_region_by_code(db, region_code)
    if not region:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"예보 구역을 찾을 수 없습니다: {region_code}",
        )

    forecasts = weather_crud.get_temperature_forecasts_by_region(db, region_code, base_time)
    if not forecasts:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="해당 구역의 기온 예보 데이터가 없습니다. 먼저 /weather/sync를 실행하세요.",
        )
    return forecasts


@router.get("/summary", response_model=list[RegionForecastSummary])
def get_forecast_summary(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """지도 표시용: 전체 구역별 최신 예보 요약 조회"""
    regions = weather_crud.get_all_regions(db)
    if not regions:
        return []

    # 최신 육상/기온 예보 전체 조회
    land_forecasts = weather_crud.get_latest_land_forecast_all(db)
    temp_forecasts = weather_crud.get_latest_temperature_forecast_all(db)

    # 구역코드 → 예보 데이터 매핑
    land_map: dict[str, list] = {}
    for f in land_forecasts:
        land_map.setdefault(f.region_code, []).append(f)

    temp_map: dict[str, list] = {}
    for f in temp_forecasts:
        temp_map.setdefault(f.region_code, []).append(f)

    summaries = []
    for region in regions:
        summary = RegionForecastSummary(
            region_code=region.region_code,
            region_name=region.region_name,
            region_type=region.region_type,
            latitude=region.latitude,
            longitude=region.longitude,
            land_region_code=region.land_region_code,
        )

        # 육상예보: 해당 구역 또는 연계 육상구역
        land_code = (
            region.land_region_code
            if region.region_type == "temp"
            else region.region_code
        )
        if land_code in land_map:
            land_list = land_map[land_code]
            # None이 아닌 첫 번째 예보일을 대표값으로 사용 (D+3 오전이 없는 경우 대비)
            first = next(
                (f for f in land_list if f.weather_am is not None),
                land_list[0],
            )
            summary.weather_am = first.weather_am
            summary.weather_pm = first.weather_pm
            summary.rain_prob_am = first.rain_prob_am
            summary.rain_prob_pm = first.rain_prob_pm
            # 전체 예보 목록 (D+3~D+10)
            summary.forecasts = [
                {
                    "day": f.forecast_day,
                    "weather_am": f.weather_am,
                    "weather_pm": f.weather_pm,
                    "rain_prob_am": f.rain_prob_am,
                    "rain_prob_pm": f.rain_prob_pm,
                }
                for f in land_list
            ]

        # 기온예보: 기온구역은 직접 조회
        if region.region_code in temp_map:
            temp_list = temp_map[region.region_code]
            first_temp = next(
                (t for t in temp_list if t.temp_min is not None),
                temp_list[0],
            )
            summary.temp_min = first_temp.temp_min
            summary.temp_max = first_temp.temp_max
            # 기온 데이터 forecasts에 병합
            temp_by_day = {t.forecast_day: t for t in temp_list}
            for fc in summary.forecasts:
                t = temp_by_day.get(fc["day"])
                if t:
                    fc["temp_min"] = t.temp_min
                    fc["temp_max"] = t.temp_max

        summaries.append(summary)

    return summaries
