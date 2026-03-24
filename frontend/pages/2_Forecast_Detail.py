import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pandas as pd
import streamlit as st

from utils.api_client import WeatherAPIClient, APIError
from utils.auth import is_logged_in, get_access_token, get_username, clear_auth, require_login
from utils.map_utils import get_weather_color, get_weather_emoji, get_temp_color
from utils.styles import apply_glassmorphism_css

st.set_page_config(
    page_title="예보 상세 | 중기예보 지도",
    page_icon="📊",
    layout="wide",
)

apply_glassmorphism_css()

client = WeatherAPIClient()

# ── 사이드바 ───────────────────────────────────
with st.sidebar:
    st.markdown("<h2 style='color:#4facfe'>📊 예보 상세</h2>", unsafe_allow_html=True)
    st.markdown("---")
    if is_logged_in():
        st.success(f"✅ {get_username()} 님")
        if st.button("🚪 로그아웃", use_container_width=True):
            clear_auth()
            st.rerun()
    st.page_link("app.py", label="🗺️ 지도 홈으로", icon="🏠")
    st.page_link("pages/1_Account.py", label="👤 계정 관리", icon="👤")

# ── 로그인 확인 ────────────────────────────────
st.markdown(
    "<h1 style='text-align:center'>📊 중기예보 상세 조회</h1>",
    unsafe_allow_html=True,
)

if not require_login():
    st.stop()

# ── 탭 구성 ───────────────────────────────────
tab_land, tab_temp = st.tabs(["🌥️ 육상예보", "🌡️ 기온예보"])

token = get_access_token()


def _color_weather_cell(val):
    """DataFrame 셀 날씨 색상 스타일링"""
    color = get_weather_color(val)
    text_color = "#000" if color in ("#FFD700", "#87CEEB", "#ADD8E6", "#E0FFFF") else "#fff"
    return f"background-color:{color}; color:{text_color}; border-radius:4px; padding:2px 6px"


def _color_temp_cell(val):
    """DataFrame 셀 기온 색상 스타일링"""
    try:
        temp = int(str(val).replace("°C", "").strip())
        color = get_temp_color(temp)
        return f"background-color:{color}; color:#fff; border-radius:4px"
    except (ValueError, TypeError):
        return ""


# ── 육상예보 탭 ────────────────────────────────
with tab_land:
    st.markdown("#### 🌥️ 중기육상예보 (D+3 ~ D+10)")
    st.caption("강수확률 및 날씨 상태 색상으로 표시 | 지도에서 데이터를 먼저 불러오세요.")

    if "forecast_data" not in st.session_state:
        st.info("메인 지도 페이지에서 '예보 데이터 불러오기'를 먼저 실행하세요.")
    else:
        summary_list = st.session_state["forecast_data"]
        # 육상 예보 구역만 필터
        land_regions = [r for r in summary_list if r.get("region_type") == "land"]

        if not land_regions:
            st.warning("육상예보 데이터가 없습니다.")
        else:
            # 구역 선택
            region_names = [r["region_name"] for r in land_regions]
            selected_name = st.selectbox(
                "예보 구역 선택", region_names, key="land_region_select"
            )
            selected = next((r for r in land_regions if r["region_name"] == selected_name), None)

            if selected and selected.get("forecasts"):
                forecasts = selected["forecasts"]

                # 데이터프레임 구성
                rows = []
                for fc in forecasts:
                    day = fc.get("day", "")
                    rows.append(
                        {
                            "예보일": f"D+{day}",
                            "오전 날씨": f"{get_weather_emoji(fc.get('weather_am'))} {fc.get('weather_am') or '-'}",
                            "오후 날씨": f"{get_weather_emoji(fc.get('weather_pm'))} {fc.get('weather_pm') or '-'}",
                            "오전 강수확률": f"{fc.get('rain_prob_am', '-')}%" if fc.get('rain_prob_am') is not None else "-",
                            "오후 강수확률": f"{fc.get('rain_prob_pm', '-')}%" if fc.get('rain_prob_pm') is not None else "-",
                        }
                    )

                df = pd.DataFrame(rows)
                st.dataframe(df, use_container_width=True, hide_index=True)

                # 강수확률 시각화
                st.markdown("##### 강수확률 추이")
                rain_data = {
                    "예보일": [f"D+{fc['day']}" for fc in forecasts],
                    "오전(%)": [fc.get("rain_prob_am", 0) or 0 for fc in forecasts],
                    "오후(%)": [fc.get("rain_prob_pm", 0) or 0 for fc in forecasts],
                }
                rain_df = pd.DataFrame(rain_data).set_index("예보일")
                st.bar_chart(rain_df, use_container_width=True, height=250)
            else:
                st.info(f"'{selected_name}' 구역의 예보 데이터가 없습니다.")

# ── 기온예보 탭 ────────────────────────────────
with tab_temp:
    st.markdown("#### 🌡️ 중기기온예보 (D+3 ~ D+10)")
    st.caption("최저/최고기온 추이 확인 | 색상: 파랑(저온) → 빨강(고온)")

    if "forecast_data" not in st.session_state:
        st.info("메인 지도 페이지에서 '예보 데이터 불러오기'를 먼저 실행하세요.")
    else:
        summary_list = st.session_state["forecast_data"]
        # 기온 예보 구역만 필터
        temp_regions = [r for r in summary_list if r.get("region_type") == "temp"]

        if not temp_regions:
            st.warning("기온예보 데이터가 없습니다.")
        else:
            region_names = [r["region_name"] for r in temp_regions]
            selected_name = st.selectbox(
                "도시 선택", region_names, key="temp_region_select"
            )
            selected = next((r for r in temp_regions if r["region_name"] == selected_name), None)

            if selected and selected.get("forecasts"):
                forecasts = selected["forecasts"]

                # 기온 데이터프레임
                rows = []
                for fc in forecasts:
                    day = fc.get("day", "")
                    mn = fc.get("temp_min")
                    mx = fc.get("temp_max")
                    rows.append(
                        {
                            "예보일": f"D+{day}",
                            "최저기온 (°C)": mn if mn is not None else "-",
                            "최고기온 (°C)": mx if mx is not None else "-",
                            "날씨(오전)": f"{get_weather_emoji(fc.get('weather_am'))} {fc.get('weather_am') or '-'}",
                        }
                    )

                df = pd.DataFrame(rows)
                st.dataframe(df, use_container_width=True, hide_index=True)

                # 기온 추이 차트
                st.markdown("##### 기온 추이")
                valid_rows = [
                    fc for fc in forecasts
                    if fc.get("temp_min") is not None and fc.get("temp_max") is not None
                ]
                if valid_rows:
                    temp_data = {
                        "예보일": [f"D+{fc['day']}" for fc in valid_rows],
                        "최저기온": [fc["temp_min"] for fc in valid_rows],
                        "최고기온": [fc["temp_max"] for fc in valid_rows],
                    }
                    temp_df = pd.DataFrame(temp_data).set_index("예보일")
                    st.line_chart(temp_df, use_container_width=True, height=280)
                else:
                    st.info("기온 데이터가 없습니다.")
            else:
                st.info(f"'{selected_name}'의 기온 예보 데이터가 없습니다.")
