from datetime import datetime, timedelta

import requests
from sqlalchemy.orm import Session

from backend.config import settings
from backend.crud import weather as weather_crud
from backend.database.models import ForecastRegion

# ──────────────────────────────────────────────
# 예보 구역 상수 정의
# ──────────────────────────────────────────────

# 중기육상예보 구역 (getMidLandFcst)
LAND_REGIONS = [
    {"region_code": "11B00000", "region_name": "서울/인천/경기도", "latitude": 37.5662, "longitude": 126.9784},
    {"region_code": "11D10000", "region_name": "강원도 영서", "latitude": 37.8541, "longitude": 127.7300},
    {"region_code": "11D20000", "region_name": "강원도 영동", "latitude": 37.7519, "longitude": 128.8959},
    {"region_code": "11C20000", "region_name": "충청남도", "latitude": 36.5184, "longitude": 126.8000},
    {"region_code": "11C10000", "region_name": "충청북도", "latitude": 36.6357, "longitude": 127.4917},
    {"region_code": "11F20000", "region_name": "전라남도", "latitude": 34.8161, "longitude": 126.4629},
    {"region_code": "11F10000", "region_name": "전라북도", "latitude": 35.8204, "longitude": 127.1088},
    {"region_code": "11H10000", "region_name": "경상북도", "latitude": 36.5760, "longitude": 128.5056},
    {"region_code": "11H20000", "region_name": "경상남도", "latitude": 35.2383, "longitude": 128.6922},
    {"region_code": "11G00000", "region_name": "제주도", "latitude": 33.4890, "longitude": 126.4983},
]

# 중기기온예보 구역 (getMidTa)
TEMP_REGIONS = [
    {"region_code": "11B10101", "region_name": "서울", "latitude": 37.5665, "longitude": 126.9780, "land_region_code": "11B00000"},
    {"region_code": "11B20201", "region_name": "인천", "latitude": 37.4563, "longitude": 126.7052, "land_region_code": "11B00000"},
    {"region_code": "11B20401", "region_name": "수원", "latitude": 37.2636, "longitude": 127.0286, "land_region_code": "11B00000"},
    {"region_code": "11C10301", "region_name": "청주", "latitude": 36.6424, "longitude": 127.4890, "land_region_code": "11C10000"},
    {"region_code": "11C20401", "region_name": "대전", "latitude": 36.3504, "longitude": 127.3845, "land_region_code": "11C20000"},
    {"region_code": "11D10301", "region_name": "춘천", "latitude": 37.8747, "longitude": 127.7342, "land_region_code": "11D10000"},
    {"region_code": "11D20501", "region_name": "강릉", "latitude": 37.7519, "longitude": 128.8760, "land_region_code": "11D20000"},
    {"region_code": "11F10201", "region_name": "전주", "latitude": 35.8242, "longitude": 127.1480, "land_region_code": "11F10000"},
    {"region_code": "11F20401", "region_name": "광주", "latitude": 35.1596, "longitude": 126.8526, "land_region_code": "11F20000"},
    {"region_code": "11H10201", "region_name": "대구", "latitude": 35.8714, "longitude": 128.6014, "land_region_code": "11H10000"},
    {"region_code": "11H10701", "region_name": "안동", "latitude": 36.5684, "longitude": 128.7294, "land_region_code": "11H10000"},
    {"region_code": "11H20101", "region_name": "부산", "latitude": 35.1796, "longitude": 129.0756, "land_region_code": "11H20000"},
    {"region_code": "11H20201", "region_name": "창원", "latitude": 35.2280, "longitude": 128.6811, "land_region_code": "11H20000"},
    {"region_code": "11G00201", "region_name": "제주", "latitude": 33.5097, "longitude": 126.5219, "land_region_code": "11G00000"},
]


def get_latest_tmfc() -> str:
    """현재 시각 기준 가장 최근 기상청 발표시각 계산

    기상청 중기예보는 하루 두 번 발표: 06:00, 18:00
    Returns: YYYYMMDDHHMI 형식 문자열 (예: 202403240600)
    """
    now = datetime.now()
    if now.hour >= 18:
        # 오늘 18시 발표
        return now.strftime("%Y%m%d") + "1800"
    elif now.hour >= 6:
        # 오늘 06시 발표
        return now.strftime("%Y%m%d") + "0600"
    else:
        # 어제 18시 발표
        yesterday = now - timedelta(days=1)
        return yesterday.strftime("%Y%m%d") + "1800"


def _call_weather_api(endpoint: str, params: dict) -> dict | None:
    """기상청 API 호출 공통 함수

    Args:
        endpoint: API 엔드포인트 경로 (예: /getMidLandFcst)
        params: 쿼리 파라미터
    Returns:
        API 응답 JSON 또는 None (오류 시)
    """
    url = f"{settings.WEATHER_API_BASE_URL}{endpoint}"
    base_params = {
        "serviceKey": settings.WEATHER_API_KEY,
        "dataType": "JSON",
        "numOfRows": 10,
        "pageNo": 1,
    }
    base_params.update(params)

    try:
        response = requests.get(url, params=base_params, timeout=10)
        response.raise_for_status()
        data = response.json()

        # API 응답 코드 확인
        result_code = (
            data.get("response", {})
            .get("header", {})
            .get("resultCode", "")
        )
        if result_code != "00":
            result_msg = data.get("response", {}).get("header", {}).get("resultMsg", "")
            raise ValueError(f"API 오류: {result_code} - {result_msg}")

        return data
    except requests.exceptions.Timeout:
        raise RuntimeError("기상청 API 요청 시간 초과")
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"기상청 API 요청 실패: {str(e)}")


def fetch_and_store_land_forecast(db: Session, region_code: str, tmfc: str) -> int:
    """중기육상예보 API 호출 → DB 저장

    Args:
        db: DB 세션
        region_code: 육상예보구역코드
        tmfc: 발표시각 (YYYYMMDDHHMI)
    Returns:
        저장된 레코드 수
    """
    data = _call_weather_api("/getMidLandFcst", {"regId": region_code, "tmFc": tmfc})

    items = (
        data.get("response", {})
        .get("body", {})
        .get("items", {})
        .get("item", [])
    )
    if not items:
        return 0

    item = items[0] if isinstance(items, list) else items
    saved = 0

    # D+3 ~ D+7: 오전/오후 구분, D+8 ~ D+10: 구분 없음
    for day in range(3, 8):
        weather_am = item.get(f"wf{day}Am")
        weather_pm = item.get(f"wf{day}Pm")
        rain_prob_am = item.get(f"rnSt{day}Am")
        rain_prob_pm = item.get(f"rnSt{day}Pm")
        weather_crud.upsert_land_forecast(
            db, region_code, tmfc, day, weather_am, weather_pm, rain_prob_am, rain_prob_pm
        )
        saved += 1

    for day in range(8, 11):
        weather_str = item.get(f"wf{day}")
        rain_prob = item.get(f"rnSt{day}")
        weather_crud.upsert_land_forecast(
            db, region_code, tmfc, day, weather_str, weather_str, rain_prob, rain_prob
        )
        saved += 1

    return saved


def fetch_and_store_temperature(db: Session, region_code: str, tmfc: str) -> int:
    """중기기온예보 API 호출 → DB 저장

    Args:
        db: DB 세션
        region_code: 기온예보구역코드
        tmfc: 발표시각 (YYYYMMDDHHMI)
    Returns:
        저장된 레코드 수
    """
    data = _call_weather_api("/getMidTa", {"regId": region_code, "tmFc": tmfc})

    items = (
        data.get("response", {})
        .get("body", {})
        .get("items", {})
        .get("item", [])
    )
    if not items:
        return 0

    item = items[0] if isinstance(items, list) else items
    saved = 0

    for day in range(3, 11):
        temp_min = item.get(f"taMin{day}")
        temp_max = item.get(f"taMax{day}")
        weather_crud.upsert_temperature_forecast(
            db, region_code, tmfc, day, temp_min, temp_max
        )
        saved += 1

    return saved


def seed_regions(db: Session) -> None:
    """DB에 예보 구역 기본 데이터 적재 (최초 1회 실행)"""
    existing = db.query(ForecastRegion).count()
    if existing > 0:
        return

    # 육상예보 구역 적재
    for r in LAND_REGIONS:
        region = ForecastRegion(
            region_code=r["region_code"],
            region_name=r["region_name"],
            region_type="land",
            latitude=r["latitude"],
            longitude=r["longitude"],
            land_region_code=None,
        )
        db.add(region)

    # 기온예보 구역 적재
    for r in TEMP_REGIONS:
        region = ForecastRegion(
            region_code=r["region_code"],
            region_name=r["region_name"],
            region_type="temp",
            latitude=r["latitude"],
            longitude=r["longitude"],
            land_region_code=r["land_region_code"],
        )
        db.add(region)

    db.commit()


def sync_all_forecasts(db: Session) -> dict:
    """모든 예보 구역의 최신 데이터를 API에서 받아 DB에 저장

    Returns:
        동기화 결과 요약 딕셔너리
    """
    tmfc = get_latest_tmfc()
    land_synced = 0
    temp_synced = 0
    errors = []

    # 육상예보 동기화
    for region in LAND_REGIONS:
        try:
            count = fetch_and_store_land_forecast(db, region["region_code"], tmfc)
            land_synced += 1
        except Exception as e:
            errors.append(f"[육상] {region['region_name']}: {str(e)}")

    # 기온예보 동기화
    for region in TEMP_REGIONS:
        try:
            count = fetch_and_store_temperature(db, region["region_code"], tmfc)
            temp_synced += 1
        except Exception as e:
            errors.append(f"[기온] {region['region_name']}: {str(e)}")

    return {
        "status": "success" if not errors else "partial",
        "base_time": tmfc,
        "land_regions_synced": land_synced,
        "temp_regions_synced": temp_synced,
        "message": f"동기화 완료 (육상: {land_synced}, 기온: {temp_synced})"
        + (f" / 오류 {len(errors)}건" if errors else ""),
        "errors": errors,
    }
