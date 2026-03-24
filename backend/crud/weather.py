from sqlalchemy.orm import Session
from sqlalchemy.dialects.sqlite import insert

from backend.database.models import ForecastRegion, MidLandForecast, MidTemperatureForecast


# ──────────────────────────────────────────────
# 예보 구역 CRUD
# ──────────────────────────────────────────────


def get_all_regions(db: Session) -> list[ForecastRegion]:
    """모든 예보 구역 조회"""
    return db.query(ForecastRegion).all()


def get_regions_by_type(db: Session, region_type: str) -> list[ForecastRegion]:
    """유형별 예보 구역 조회 (land / temp)"""
    return db.query(ForecastRegion).filter(ForecastRegion.region_type == region_type).all()


def get_region_by_code(db: Session, region_code: str) -> ForecastRegion | None:
    """구역코드로 예보 구역 단건 조회"""
    return db.query(ForecastRegion).filter(ForecastRegion.region_code == region_code).first()


# ──────────────────────────────────────────────
# 중기육상예보 CRUD
# ──────────────────────────────────────────────


def upsert_land_forecast(
    db: Session,
    region_code: str,
    base_time: str,
    forecast_day: int,
    weather_am: str | None,
    weather_pm: str | None,
    rain_prob_am: int | None,
    rain_prob_pm: int | None,
) -> MidLandForecast:
    """중기육상예보 Upsert (없으면 INSERT, 있으면 UPDATE)"""
    existing = (
        db.query(MidLandForecast)
        .filter(
            MidLandForecast.region_code == region_code,
            MidLandForecast.base_time == base_time,
            MidLandForecast.forecast_day == forecast_day,
        )
        .first()
    )

    if existing:
        existing.weather_am = weather_am
        existing.weather_pm = weather_pm
        existing.rain_prob_am = rain_prob_am
        existing.rain_prob_pm = rain_prob_pm
        db.commit()
        db.refresh(existing)
        return existing
    else:
        record = MidLandForecast(
            region_code=region_code,
            base_time=base_time,
            forecast_day=forecast_day,
            weather_am=weather_am,
            weather_pm=weather_pm,
            rain_prob_am=rain_prob_am,
            rain_prob_pm=rain_prob_pm,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record


def get_land_forecasts_by_region(
    db: Session, region_code: str, base_time: str | None = None
) -> list[MidLandForecast]:
    """구역별 육상예보 조회 (base_time 미지정 시 최신 발표 기준)"""
    query = db.query(MidLandForecast).filter(MidLandForecast.region_code == region_code)

    if base_time:
        query = query.filter(MidLandForecast.base_time == base_time)
    else:
        # 최신 발표시각 자동 조회
        latest = (
            db.query(MidLandForecast.base_time)
            .filter(MidLandForecast.region_code == region_code)
            .order_by(MidLandForecast.base_time.desc())
            .first()
        )
        if latest:
            query = query.filter(MidLandForecast.base_time == latest[0])

    return query.order_by(MidLandForecast.forecast_day).all()


def get_latest_land_forecast_all(db: Session) -> list[MidLandForecast]:
    """전체 구역의 최신 육상예보 조회 (각 구역별 최신 base_time 기준)"""
    # 구역별 최신 base_time 서브쿼리
    from sqlalchemy import func
    subq = (
        db.query(
            MidLandForecast.region_code,
            func.max(MidLandForecast.base_time).label("max_base_time"),
        )
        .group_by(MidLandForecast.region_code)
        .subquery()
    )

    return (
        db.query(MidLandForecast)
        .join(
            subq,
            (MidLandForecast.region_code == subq.c.region_code)
            & (MidLandForecast.base_time == subq.c.max_base_time),
        )
        .order_by(MidLandForecast.region_code, MidLandForecast.forecast_day)
        .all()
    )


# ──────────────────────────────────────────────
# 중기기온예보 CRUD
# ──────────────────────────────────────────────


def upsert_temperature_forecast(
    db: Session,
    region_code: str,
    base_time: str,
    forecast_day: int,
    temp_min: int | None,
    temp_max: int | None,
) -> MidTemperatureForecast:
    """중기기온예보 Upsert"""
    existing = (
        db.query(MidTemperatureForecast)
        .filter(
            MidTemperatureForecast.region_code == region_code,
            MidTemperatureForecast.base_time == base_time,
            MidTemperatureForecast.forecast_day == forecast_day,
        )
        .first()
    )

    if existing:
        existing.temp_min = temp_min
        existing.temp_max = temp_max
        db.commit()
        db.refresh(existing)
        return existing
    else:
        record = MidTemperatureForecast(
            region_code=region_code,
            base_time=base_time,
            forecast_day=forecast_day,
            temp_min=temp_min,
            temp_max=temp_max,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record


def get_temperature_forecasts_by_region(
    db: Session, region_code: str, base_time: str | None = None
) -> list[MidTemperatureForecast]:
    """구역별 기온예보 조회"""
    query = db.query(MidTemperatureForecast).filter(
        MidTemperatureForecast.region_code == region_code
    )

    if base_time:
        query = query.filter(MidTemperatureForecast.base_time == base_time)
    else:
        latest = (
            db.query(MidTemperatureForecast.base_time)
            .filter(MidTemperatureForecast.region_code == region_code)
            .order_by(MidTemperatureForecast.base_time.desc())
            .first()
        )
        if latest:
            query = query.filter(MidTemperatureForecast.base_time == latest[0])

    return query.order_by(MidTemperatureForecast.forecast_day).all()


def get_latest_temperature_forecast_all(db: Session) -> list[MidTemperatureForecast]:
    """전체 구역의 최신 기온예보 조회"""
    from sqlalchemy import func
    subq = (
        db.query(
            MidTemperatureForecast.region_code,
            func.max(MidTemperatureForecast.base_time).label("max_base_time"),
        )
        .group_by(MidTemperatureForecast.region_code)
        .subquery()
    )

    return (
        db.query(MidTemperatureForecast)
        .join(
            subq,
            (MidTemperatureForecast.region_code == subq.c.region_code)
            & (MidTemperatureForecast.base_time == subq.c.max_base_time),
        )
        .order_by(MidTemperatureForecast.region_code, MidTemperatureForecast.forecast_day)
        .all()
    )
