import streamlit as st


def apply_glassmorphism_css() -> None:
    """Glassmorphism 스타일 전역 적용"""
    st.markdown(
        """
        <style>
        /* ── 전체 배경: 그라디언트 ── */
        .stApp {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 40%, #0f3460 100%);
            min-height: 100vh;
        }

        /* ── 사이드바 glassmorphism ── */
        [data-testid="stSidebar"] {
            background: rgba(255, 255, 255, 0.05) !important;
            backdrop-filter: blur(16px) !important;
            -webkit-backdrop-filter: blur(16px) !important;
            border-right: 1px solid rgba(255, 255, 255, 0.12) !important;
        }

        [data-testid="stSidebar"] * {
            color: #e0e0e0 !important;
        }

        /* ── 메인 컨텐츠 카드 ── */
        .glass-card {
            background: rgba(255, 255, 255, 0.08);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.15);
            border-radius: 20px;
            padding: 28px 32px;
            margin-bottom: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        }

        /* ── 텍스트 색상 ── */
        h1, h2, h3, h4, h5, h6 {
            color: #ffffff !important;
            font-weight: 700 !important;
            letter-spacing: -0.3px;
        }

        p, li, span, label {
            color: #c8d6e5 !important;
        }

        /* ── 버튼 스타일 ── */
        .stButton > button {
            background: linear-gradient(135deg, rgba(79, 172, 254, 0.3), rgba(0, 242, 254, 0.3)) !important;
            backdrop-filter: blur(10px) !important;
            border: 1px solid rgba(79, 172, 254, 0.5) !important;
            border-radius: 12px !important;
            color: #ffffff !important;
            font-weight: 600 !important;
            padding: 10px 24px !important;
            transition: all 0.3s ease !important;
        }

        .stButton > button:hover {
            background: linear-gradient(135deg, rgba(79, 172, 254, 0.5), rgba(0, 242, 254, 0.5)) !important;
            box-shadow: 0 4px 20px rgba(79, 172, 254, 0.4) !important;
            transform: translateY(-1px) !important;
        }

        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%) !important;
            border: none !important;
            box-shadow: 0 4px 15px rgba(79, 172, 254, 0.4) !important;
        }

        /* ── 입력 필드 ── */
        .stTextInput > div > div > input,
        .stTextInput > div > div > input:focus {
            background: rgba(255, 255, 255, 0.08) !important;
            border: 1px solid rgba(255, 255, 255, 0.2) !important;
            border-radius: 10px !important;
            color: #ffffff !important;
            padding: 10px 16px !important;
        }

        .stTextInput > div > div > input::placeholder {
            color: rgba(255, 255, 255, 0.4) !important;
        }

        /* ── 알림 메시지 glassmorphism ── */
        [data-testid="stAlert"] {
            background: rgba(255, 255, 255, 0.07) !important;
            backdrop-filter: blur(10px) !important;
            border-radius: 12px !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
        }

        /* ── 탭 스타일 ── */
        .stTabs [data-baseweb="tab-list"] {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 12px;
            padding: 4px;
            gap: 4px;
        }

        .stTabs [data-baseweb="tab"] {
            background: transparent !important;
            border-radius: 8px !important;
            color: rgba(255, 255, 255, 0.6) !important;
            font-weight: 600 !important;
        }

        .stTabs [aria-selected="true"] {
            background: rgba(79, 172, 254, 0.25) !important;
            color: #4facfe !important;
        }

        /* ── 데이터프레임 ── */
        [data-testid="stDataFrame"] {
            background: rgba(255, 255, 255, 0.05) !important;
            border-radius: 12px !important;
        }

        /* ── 구분선 ── */
        hr {
            border-color: rgba(255, 255, 255, 0.1) !important;
        }

        /* ── 스피너 ── */
        [data-testid="stSpinner"] {
            color: #4facfe !important;
        }

        /* ── 메트릭 카드 ── */
        [data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.07);
            border-radius: 12px;
            padding: 16px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }

        [data-testid="stMetricValue"] {
            color: #4facfe !important;
            font-size: 1.8rem !important;
        }

        [data-testid="stMetricLabel"] {
            color: #c8d6e5 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def glass_card(content: str) -> None:
    """Glassmorphism 카드로 HTML 콘텐츠 래핑"""
    st.markdown(
        f'<div class="glass-card">{content}</div>',
        unsafe_allow_html=True,
    )
