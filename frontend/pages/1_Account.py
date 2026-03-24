import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import streamlit as st

from utils.api_client import WeatherAPIClient, APIError
from utils.auth import is_logged_in, get_access_token, get_username, save_auth, clear_auth
from utils.styles import apply_glassmorphism_css

st.set_page_config(
    page_title="계정 관리 | 중기예보 지도",
    page_icon="👤",
    layout="centered",
)

apply_glassmorphism_css()

client = WeatherAPIClient()

# ── 사이드바 ───────────────────────────────────
with st.sidebar:
    st.markdown("<h2 style='color:#4facfe'>👤 계정 관리</h2>", unsafe_allow_html=True)
    st.markdown("---")
    if is_logged_in():
        st.success(f"✅ {get_username()} 님")
        if st.button("🚪 로그아웃", use_container_width=True):
            clear_auth()
            st.rerun()
    st.page_link("app.py", label="🗺️ 지도 홈으로", icon="🏠")

# ── 메인 ───────────────────────────────────────
st.markdown(
    "<h1 style='text-align:center'>👤 계정 관리</h1>",
    unsafe_allow_html=True,
)

if is_logged_in():
    # ── 로그인 상태: 사용자 정보 표시 ──
    st.markdown("---")
    st.markdown("### 📋 내 정보")

    with st.spinner("사용자 정보 불러오는 중..."):
        try:
            info = client.get_me(get_access_token())
            col1, col2 = st.columns(2)
            with col1:
                st.metric("아이디", info.get("username", "-"))
                st.metric("계정 상태", "활성" if info.get("is_active") else "비활성")
            with col2:
                st.metric("이메일", info.get("email", "-"))
                created = info.get("created_at", "")
                if created:
                    created = created[:10]  # YYYY-MM-DD
                st.metric("가입일", created)
        except APIError as e:
            st.error(f"정보를 불러오지 못했습니다: {e}")

    st.markdown("---")
    if st.button("🚪 로그아웃", type="primary"):
        clear_auth()
        st.success("로그아웃 되었습니다.")
        st.rerun()

else:
    # ── 비로그인 상태: 로그인 / 회원가입 탭 ──
    tab_login, tab_register = st.tabs(["🔑 로그인", "📝 회원가입"])

    # ── 로그인 탭 ──────────────────────────────
    with tab_login:
        st.markdown("<br>", unsafe_allow_html=True)
        with st.form("login_form"):
            st.markdown("#### 로그인")
            username = st.text_input("아이디", placeholder="등록된 아이디")
            password = st.text_input("비밀번호", type="password", placeholder="비밀번호")
            submitted = st.form_submit_button("로그인", use_container_width=True, type="primary")

        if submitted:
            if not username or not password:
                st.warning("아이디와 비밀번호를 입력하세요.")
            else:
                with st.spinner("로그인 중..."):
                    try:
                        result = client.login(username, password)
                        save_auth(result["access_token"], result["username"])
                        st.success(f"✅ {result['username']}님, 로그인 성공!")
                        st.balloons()
                        st.rerun()
                    except APIError as e:
                        st.error(f"❌ {e}")

    # ── 회원가입 탭 ────────────────────────────
    with tab_register:
        st.markdown("<br>", unsafe_allow_html=True)
        with st.form("register_form"):
            st.markdown("#### 회원가입")
            new_username = st.text_input("아이디", placeholder="2자 이상, 50자 이하")
            new_email = st.text_input("이메일", placeholder="example@email.com")
            new_password = st.text_input(
                "비밀번호", type="password", placeholder="8자 이상"
            )
            new_password2 = st.text_input(
                "비밀번호 확인", type="password", placeholder="비밀번호 재입력"
            )
            submitted = st.form_submit_button(
                "회원가입", use_container_width=True, type="primary"
            )

        if submitted:
            # 유효성 검사
            if not all([new_username, new_email, new_password, new_password2]):
                st.warning("모든 항목을 입력하세요.")
            elif len(new_username) < 2:
                st.warning("아이디는 2자 이상이어야 합니다.")
            elif len(new_password) < 8:
                st.warning("비밀번호는 8자 이상이어야 합니다.")
            elif new_password != new_password2:
                st.error("비밀번호가 일치하지 않습니다.")
            else:
                with st.spinner("회원가입 중..."):
                    try:
                        result = client.register(new_username, new_email, new_password)
                        st.success(
                            f"✅ 회원가입 완료! '{result['username']}'님, 환영합니다!\n\n"
                            "위의 로그인 탭에서 로그인하세요."
                        )
                    except APIError as e:
                        st.error(f"❌ 회원가입 실패: {e}")
