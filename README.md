# 🗺️ 한국 중기예보 지도 앱

공공데이터포털 기상청 중기예보 API를 활용하여 한국 지도 위에 날씨 예보를 시각화하는 풀스택 웹 앱입니다.

## 기술 스택

| 구분 | 기술 |
|------|------|
| Frontend | Streamlit + Folium (지도) |
| Backend | FastAPI |
| DB | SQLite3 (SQLAlchemy ORM) |
| 인증 | JWT (python-jose + bcrypt) |
| 패키지 관리 | uv |

---

## 프로젝트 구조

```
.
├── backend/
│   ├── main.py                  # FastAPI 앱 진입점
│   ├── config.py                # 환경변수 설정
│   ├── database/
│   │   ├── connection.py        # SQLAlchemy 엔진/세션
│   │   └── models.py            # ORM 모델 (4개 테이블)
│   ├── routers/
│   │   ├── auth.py              # 인증 API (/auth/*)
│   │   └── weather.py           # 날씨 API (/weather/*)
│   ├── schemas/
│   │   ├── user.py              # 사용자 스키마
│   │   └── weather.py           # 날씨 스키마
│   ├── crud/
│   │   ├── user.py              # 사용자 CRUD
│   │   └── weather.py           # 날씨 CRUD
│   └── services/
│       ├── auth_service.py      # JWT / 비밀번호 처리
│       └── weather_service.py   # 기상청 API 연동
├── frontend/
│   ├── app.py                   # 메인 페이지 (지도)
│   ├── pages/
│   │   ├── 1_Account.py         # 로그인 / 회원가입
│   │   └── 2_Forecast_Detail.py # 예보 상세 조회
│   └── utils/
│       ├── api_client.py        # FastAPI HTTP 클라이언트
│       ├── auth.py              # 세션 기반 인증 유틸
│       ├── map_utils.py         # Folium 지도 유틸
│       └── styles.py            # Glassmorphism CSS
├── .env.example                 # 환경변수 예시
├── .gitignore
├── pyproject.toml               # uv 프로젝트 설정
└── README.md
```

---

## DB 테이블 구조

| 테이블 | 설명 |
|--------|------|
| `users` | 사용자 계정 (username UNIQUE, email UNIQUE) |
| `forecast_regions` | 예보 구역 (육상 10개 + 기온 14개) |
| `mid_land_forecast` | 중기육상예보 (강수확률/날씨, UK: region_code+base_time+day) |
| `mid_temperature_forecast` | 중기기온예보 (최저/최고기온, UK: region_code+base_time+day) |

---

## 실행 방법

### 1. 사전 준비

```bash
# uv 설치 (미설치 시)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 프로젝트 루트로 이동
cd "practice 1"

# 가상환경 생성 및 패키지 설치
uv sync
```

### 2. 환경변수 설정

```bash
# .env 파일 생성
cp .env.example .env
```

`.env` 파일을 열어 아래 값을 채워주세요:

```env
# 공공데이터포털(data.go.kr)에서 기상청 중기예보 API 키 발급 후 입력
WEATHER_API_KEY=발급받은_API_키

# JWT 서명 시크릿 (32자 이상 랜덤 문자열 권장)
SECRET_KEY=your-random-secret-key-here

# 백엔드 URL (기본값 그대로 사용 가능)
BACKEND_URL=http://localhost:8000
```

> **API 키 발급**: [공공데이터포털](https://www.data.go.kr) → 기상청 중기예보조회서비스 신청

### 3. 백엔드 서버 실행

```bash
# 프로젝트 루트에서 실행
uv run uvicorn backend.main:app --reload --port 8000
```

서버 시작 시 자동으로:
- SQLite DB 및 테이블 생성
- 예보 구역 기본 데이터 적재 (24개 구역)

API 문서 확인: http://localhost:8000/docs

### 4. 프론트엔드 실행 (새 터미널)

```bash
# 프론트엔드 디렉토리에서 실행
uv run streamlit run frontend/app.py
```

브라우저: http://localhost:8501

---

## 사용 방법

1. **회원가입**: 사이드바 → "계정 관리" 페이지 → 회원가입 탭
2. **로그인**: 사이드바 인라인 로그인 폼 또는 계정 관리 페이지
3. **예보 로드**: 메인 지도 페이지 → "🌤️ 예보 데이터 불러오기" 버튼 클릭
4. **지도 확인**: 각 구역 마커 클릭 시 D+3~D+10 상세 예보 팝업
5. **상세 조회**: "📊 예보 상세" 페이지에서 표/차트로 확인

---

## API 엔드포인트

| Method | Endpoint | 설명 | 인증 |
|--------|----------|------|------|
| POST | `/auth/register` | 회원가입 | ❌ |
| POST | `/auth/login` | 로그인 (JWT 발급) | ❌ |
| GET | `/auth/me` | 내 정보 조회 | ✅ |
| POST | `/weather/sync` | 기상청 API 동기화 | ✅ |
| GET | `/weather/regions` | 예보 구역 목록 | ✅ |
| GET | `/weather/forecast/land/{code}` | 육상예보 조회 | ✅ |
| GET | `/weather/forecast/temperature/{code}` | 기온예보 조회 | ✅ |
| GET | `/weather/summary` | 전체 예보 요약 (지도용) | ✅ |

---

## 색상 범례

| 색상 | 날씨 |
|------|------|
| 🟡 금색 | 맑음 |
| 🔵 하늘색 | 구름조금 |
| ⚫ 회색 | 구름많음/흐림 |
| 🔵 파랑 | 비 |
| 🔷 연청색 | 눈/비 |
| ⬜ 연백색 | 눈 |

기온 마커: 파랑(저온 ≤0°C) → 초록(15~20°C) → 주황(25°C) → 빨강(30°C↑)
