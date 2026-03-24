import sys
import os

# 루트 경로를 Python 모듈 탐색 경로에 추가
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from streamlit_folium import st_folium

from utils.api_client import WeatherAPIClient, APIError
from utils.auth import (
    is_logged_in,
    get_access_token,
    get_username,
    save_auth,
    clear_auth,
)
from utils.map_utils import create_base_map, add_forecast_to_map
from utils.styles import apply_glassmorphism_css

# ── 페이지 설정 ────────────────────────────────
st.set_page_config(
    page_title="중기예보 지도",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_glassmorphism_css()

client = WeatherAPIClient()

# ── 사이드바 ────────────────────────────────────
with st.sidebar:
    st.markdown(
        "<h2 style='text-align:center; color:#4facfe'>🌤️ 중기예보 지도</h2>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    # 백엔드 상태 확인
    backend_ok = client.health_check()
    if backend_ok:
        st.success("🟢 서버 연결됨")
    else:
        st.error("🔴 서버 연결 실패\n\nBackend 서버를 먼저 실행하세요.")

    st.markdown("---")

    if is_logged_in():
        st.markdown(f"**👤 {get_username()}** 님")
        if st.button("🚪 로그아웃", use_container_width=True):
            clear_auth()
            st.rerun()
    else:
        st.markdown("**로그인이 필요합니다**")
        # 인라인 로그인 폼
        with st.form("sidebar_login_form"):
            username = st.text_input("아이디", placeholder="아이디 입력")
            password = st.text_input("비밀번호", type="password", placeholder="비밀번호 입력")
            submitted = st.form_submit_button("로그인", use_container_width=True)

        if submitted:
            if not username or not password:
                st.warning("아이디와 비밀번호를 입력하세요.")
            else:
                try:
                    result = client.login(username, password)
                    save_auth(result["access_token"], result["username"])
                    st.success("로그인 성공!")
                    st.rerun()
                except APIError as e:
                    st.error(f"로그인 실패: {e}")

        st.markdown("---")
        st.page_link("pages/1_Account.py", label="📝 회원가입 / 계정 관리", icon="👤")

    st.markdown("---")
    st.markdown(
        """
        <div style="font-size:11px; color:rgba(255,255,255,0.4); text-align:center">
        공공데이터포털 기상청<br>중기예보 활용 서비스
        </div>
        """,
        unsafe_allow_html=True,
    )

# ── 메인 콘텐츠 ─────────────────────────────────
st.markdown(
    "<h1 style='text-align:center; margin-bottom:4px'>🗺️ 한국 중기예보 지도</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align:center; color:rgba(255,255,255,0.6)'>기상청 중기예보 (D+3 ~ D+10) 기반 날씨 정보</p>",
    unsafe_allow_html=True,
)

# ── 예보 데이터 로드 버튼 ──────────────────────
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    if is_logged_in():
        if st.button(
            "🌤️ 예보 데이터 불러오기",
            use_container_width=True,
            type="primary",
            help="기상청 API에서 최신 중기예보를 가져와 지도에 표시합니다.",
        ):
            with st.spinner("🔄 기상청 API에서 데이터를 가져오는 중..."):
                try:
                    token = get_access_token()
                    sync_result = client.sync_weather(token)
                    st.session_state["sync_result"] = sync_result

                    summary = client.get_forecast_summary(token)
                    st.session_state["forecast_data"] = summary
                    st.success(f"✅ {sync_result.get('message', '동기화 완료')}")
                except APIError as e:
                    st.error(f"❌ 데이터 로드 실패: {e}")
    else:
        st.info("🔐 예보 데이터를 보려면 사이드바에서 로그인하세요.")

# ── 지도 렌더링 ────────────────────────────────
m = create_base_map()

if "forecast_data" in st.session_state and st.session_state["forecast_data"]:
    m = add_forecast_to_map(m, st.session_state["forecast_data"])

st.markdown("---")
map_result = st_folium(m, use_container_width=True, height=580, returned_objects=[])

# ── 범례는 지도 위 오버레이로 표시됨 (map_utils.py legend_html 참고) ──
if False:  # 하단 범례 제거 (지도 위로 이동)
    cols = st.columns(6)
    legend_items = [
        ("☀️ 맑음", "#FFD700"),
        ("🌤️ 구름조금", "#87CEEB"),
        ("⛅ 구름많음", "#708090"),
        ("☁️ 흐림", "#696969"),
        ("🌧️ 비", "#1E90FF"),
        ("❄️ 눈", "#ADD8E6"),
    ]
    for col, (label, color) in zip(cols, legend_items):
        with col:
            st.markdown(
                f"""
                <div style="
                    background:{color};
                    border-radius:8px;
                    padding:8px;
                    text-align:center;
                    font-size:12px;
                    font-weight:bold;
                    color:#111;
                    border: 1px solid rgba(255,255,255,0.3)
                ">{label}</div>
                """,
                unsafe_allow_html=True,
            )
