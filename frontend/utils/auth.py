import streamlit as st


def is_logged_in() -> bool:
    """로그인 여부 확인"""
    return bool(st.session_state.get("access_token"))


def get_access_token() -> str | None:
    """저장된 JWT 액세스 토큰 반환"""
    return st.session_state.get("access_token")


def get_username() -> str:
    """로그인된 사용자명 반환"""
    return st.session_state.get("username", "사용자")


def save_auth(token: str, username: str) -> None:
    """로그인 성공 시 세션에 토큰 저장"""
    st.session_state["access_token"] = token
    st.session_state["username"] = username


def clear_auth() -> None:
    """로그아웃: 세션에서 인증 정보 제거"""
    for key in ("access_token", "username", "forecast_data"):
        st.session_state.pop(key, None)


def get_auth_header() -> dict:
    """API 요청용 Authorization 헤더 반환"""
    token = get_access_token()
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}


def require_login() -> bool:
    """로그인 필요 페이지에서 사용: 미로그인 시 안내 메시지 표시 후 False 반환"""
    if not is_logged_in():
        st.warning("🔐 이 페이지는 로그인이 필요합니다.")
        st.info("사이드바의 **로그인** 버튼을 눌러 로그인하세요.")
        return False
    return True
