import os

import requests
from dotenv import load_dotenv

# 루트 .env 로드
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


class APIError(Exception):
    """백엔드 API 오류"""
    def __init__(self, message: str, status_code: int = 0):
        super().__init__(message)
        self.status_code = status_code


class WeatherAPIClient:
    """FastAPI 백엔드 HTTP 클라이언트"""

    def __init__(self, base_url: str = BACKEND_URL):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    def _handle_response(self, response: requests.Response) -> dict:
        """공통 응답 처리 및 오류 핸들링"""
        try:
            data = response.json()
        except Exception:
            data = {"detail": response.text}

        if not response.ok:
            detail = data.get("detail", "알 수 없는 오류가 발생했습니다.")
            raise APIError(detail, response.status_code)
        return data

    # ── 인증 ──────────────────────────────────────

    def register(self, username: str, email: str, password: str) -> dict:
        """회원가입"""
        response = self.session.post(
            f"{self.base_url}/auth/register",
            json={"username": username, "email": email, "password": password},
            timeout=10,
        )
        return self._handle_response(response)

    def login(self, username: str, password: str) -> dict:
        """로그인 (JWT 토큰 반환)"""
        # OAuth2 form-data 방식
        response = self.session.post(
            f"{self.base_url}/auth/login",
            data={"username": username, "password": password},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
        )
        return self._handle_response(response)

    def get_me(self, token: str) -> dict:
        """현재 로그인 사용자 정보 조회"""
        response = self.session.get(
            f"{self.base_url}/auth/me",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        return self._handle_response(response)

    # ── 날씨 예보 ──────────────────────────────────

    def sync_weather(self, token: str) -> dict:
        """기상청 API 데이터 동기화 요청"""
        response = self.session.post(
            f"{self.base_url}/weather/sync",
            headers={"Authorization": f"Bearer {token}"},
            timeout=60,  # API 다건 호출로 시간 여유 부여
        )
        return self._handle_response(response)

    def get_regions(self, token: str, region_type: str | None = None) -> list[dict]:
        """예보 구역 목록 조회"""
        params = {}
        if region_type:
            params["region_type"] = region_type
        response = self.session.get(
            f"{self.base_url}/weather/regions",
            params=params,
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        return self._handle_response(response)

    def get_land_forecast(self, token: str, region_code: str) -> list[dict]:
        """구역별 중기육상예보 조회"""
        response = self.session.get(
            f"{self.base_url}/weather/forecast/land/{region_code}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        return self._handle_response(response)

    def get_temperature_forecast(self, token: str, region_code: str) -> list[dict]:
        """구역별 중기기온예보 조회"""
        response = self.session.get(
            f"{self.base_url}/weather/forecast/temperature/{region_code}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        return self._handle_response(response)

    def get_forecast_summary(self, token: str) -> list[dict]:
        """전체 구역 예보 요약 조회 (지도 표시용)"""
        response = self.session.get(
            f"{self.base_url}/weather/summary",
            headers={"Authorization": f"Bearer {token}"},
            timeout=15,
        )
        return self._handle_response(response)

    def health_check(self) -> bool:
        """백엔드 서버 상태 확인"""
        try:
            response = self.session.get(f"{self.base_url}/", timeout=5)
            return response.ok
        except Exception:
            return False
