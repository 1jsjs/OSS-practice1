import folium
from branca.element import MacroElement
from jinja2 import Template


class MapLegend(MacroElement):
    """Leaflet 네이티브 컨트롤로 지도 위에 날씨 색상 범례 표시

    folium.Element 방식은 streamlit-folium iframe 바깥에 주입되므로
    L.control() 기반 MacroElement를 사용해야 iframe 내부에 렌더링됨
    """

    def __init__(self, position: str = "bottomleft"):
        super().__init__()
        self._name = "MapLegend"
        self.position = position
        self._template = Template("""
            {% macro script(this, kwargs) %}
            var legend = L.control({position: '{{ this.position }}'});
            legend.onAdd = function(map) {
                var div = L.DomUtil.create('div', 'map-legend');
                div.style.cssText = [
                    'background:rgba(10,10,30,0.85)',
                    'border:1px solid rgba(255,255,255,0.2)',
                    'border-radius:14px',
                    'padding:14px 16px',
                    'font-family:sans-serif',
                    'box-shadow:0 4px 20px rgba(0,0,0,0.6)',
                    'min-width:150px',
                    'pointer-events:none',
                ].join(';');

                div.innerHTML = `
                    <div style="color:#fff;font-weight:700;font-size:13px;margin-bottom:9px">
                        &#127752; 날씨 색상 범례
                    </div>
                    <div style="display:flex;flex-direction:column;gap:5px">
                        <div style="display:flex;align-items:center;gap:8px">
                            <div style="width:14px;height:14px;border-radius:50%;background:#FFD700;flex-shrink:0"></div>
                            <span style="color:#e0e0e0;font-size:12px">&#9728; 맑음</span>
                        </div>
                        <div style="display:flex;align-items:center;gap:8px">
                            <div style="width:14px;height:14px;border-radius:50%;background:#87CEEB;flex-shrink:0"></div>
                            <span style="color:#e0e0e0;font-size:12px">&#9925; 구름조금</span>
                        </div>
                        <div style="display:flex;align-items:center;gap:8px">
                            <div style="width:14px;height:14px;border-radius:50%;background:#708090;flex-shrink:0"></div>
                            <span style="color:#e0e0e0;font-size:12px">&#9928; 구름많음</span>
                        </div>
                        <div style="display:flex;align-items:center;gap:8px">
                            <div style="width:14px;height:14px;border-radius:50%;background:#696969;flex-shrink:0"></div>
                            <span style="color:#e0e0e0;font-size:12px">&#9729; 흐림</span>
                        </div>
                        <div style="display:flex;align-items:center;gap:8px">
                            <div style="width:14px;height:14px;border-radius:50%;background:#1E90FF;flex-shrink:0"></div>
                            <span style="color:#e0e0e0;font-size:12px">&#127783; 비</span>
                        </div>
                        <div style="display:flex;align-items:center;gap:8px">
                            <div style="width:14px;height:14px;border-radius:50%;background:#ADD8E6;flex-shrink:0"></div>
                            <span style="color:#e0e0e0;font-size:12px">&#10052; 눈</span>
                        </div>
                    </div>
                    <div style="border-top:1px solid rgba(255,255,255,0.15);margin:9px 0 7px"></div>
                    <div style="color:#aaa;font-size:11px;margin-bottom:5px">&#127777; 기온 (최고)</div>
                    <div style="display:flex;align-items:center;gap:4px">
                        <div style="width:13px;height:13px;border-radius:50%;background:#0000FF"></div>
                        <div style="width:13px;height:13px;border-radius:50%;background:#00BFFF"></div>
                        <div style="width:13px;height:13px;border-radius:50%;background:#32CD32"></div>
                        <div style="width:13px;height:13px;border-radius:50%;background:#FFA500"></div>
                        <div style="width:13px;height:13px;border-radius:50%;background:#FF0000"></div>
                        <span style="color:#aaa;font-size:10px;margin-left:4px">저 → 고</span>
                    </div>
                `;
                return div;
            };
            legend.addTo({{ this._parent.get_name() }});
            {% endmacro %}
        """)


# ──────────────────────────────────────────────
# 날씨 색상 매핑 (지도 마커 색상)
# ──────────────────────────────────────────────

WEATHER_COLOR_MAP = {
    "맑음": "#FFD700",           # 금색
    "구름조금": "#87CEEB",       # 하늘색
    "구름많음": "#708090",       # 슬레이트 회색
    "구름많고 비": "#4169E1",    # 파랑
    "구름많고 눈": "#B0E0E6",    # 연청색
    "구름많고 비 또는 눈": "#6495ED",
    "흐림": "#696969",           # 어두운 회색
    "흐리고 비": "#1E90FF",      # 도저 블루
    "흐리고 눈": "#ADD8E6",      # 연파랑
    "흐리고 비 또는 눈": "#4169E1",
    "흐리고 소나기": "#0000CD",  # 짙은 파랑
    "비": "#1E90FF",             # 파랑
    "소나기": "#0000FF",         # 순수 파랑
    "눈/비": "#6495ED",          # 콘플라워 블루
    "눈": "#E0FFFF",             # 연청색 (흰색에 가깝게)
    "비 또는 눈": "#87CEFA",     # 연하늘색
}

WEATHER_EMOJI_MAP = {
    "맑음": "☀️",
    "구름조금": "🌤️",
    "구름많음": "⛅",
    "흐림": "☁️",
    "비": "🌧️",
    "소나기": "🌦️",
    "눈": "❄️",
    "눈/비": "🌨️",
    "비 또는 눈": "🌨️",
}


def get_weather_color(weather: str | None, rain_prob: int | None = None) -> str:
    """날씨 상태 문자열로 색상 코드 반환

    Args:
        weather: 날씨 상태 문자열 (예: '맑음', '비')
        rain_prob: 강수확률 (%) - weather가 None일 때 보조 사용
    Returns:
        HEX 색상 코드
    """
    if not weather:
        if rain_prob is not None:
            if rain_prob >= 70:
                return "#1E90FF"  # 비
            elif rain_prob >= 40:
                return "#87CEEB"  # 비 가능성
        return "#C0C0C0"  # 데이터 없음 (회색)

    # 정확히 일치하는 색상 우선
    if weather in WEATHER_COLOR_MAP:
        return WEATHER_COLOR_MAP[weather]

    # 키워드 포함 여부로 매핑
    if "눈" in weather and "비" in weather:
        return "#6495ED"
    elif "눈" in weather:
        return "#ADD8E6"
    elif "소나기" in weather:
        return "#0000FF"
    elif "비" in weather:
        return "#1E90FF"
    elif "흐림" in weather or "구름많음" in weather:
        return "#708090"
    elif "구름" in weather:
        return "#87CEEB"
    elif "맑음" in weather:
        return "#FFD700"

    return "#C0C0C0"


def get_weather_emoji(weather: str | None) -> str:
    """날씨 상태에 해당하는 이모지 반환"""
    if not weather:
        return "❓"
    for key, emoji in WEATHER_EMOJI_MAP.items():
        if key in weather:
            return emoji
    return "🌡️"


def get_temp_color(temp_max: int | None) -> str:
    """최고기온으로 색상 반환 (저온=파랑 → 고온=빨강)"""
    if temp_max is None:
        return "#C0C0C0"
    if temp_max <= 0:
        return "#0000FF"    # 파랑 (영하)
    elif temp_max <= 10:
        return "#00BFFF"    # 하늘색 (매우 차가움)
    elif temp_max <= 15:
        return "#00CED1"    # 청록색
    elif temp_max <= 20:
        return "#32CD32"    # 초록 (적정)
    elif temp_max <= 25:
        return "#FFA500"    # 주황 (따뜻함)
    elif temp_max <= 30:
        return "#FF6347"    # 토마토 (더움)
    else:
        return "#FF0000"    # 빨강 (폭염)


def create_base_map() -> folium.Map:
    """한국 중심의 기본 지도 생성"""
    return folium.Map(
        location=[36.5, 127.8],
        zoom_start=7,
        tiles="CartoDB dark_matter",  # 다크 모드 타일
        attr="CartoDB",
    )


def build_popup_html(region: dict) -> str:
    """마커 팝업 HTML 생성

    Args:
        region: 예보 요약 딕셔너리 (RegionForecastSummary 스키마 기준)
    Returns:
        HTML 문자열
    """
    name = region.get("region_name", "")
    weather_am = region.get("weather_am", "-")
    weather_pm = region.get("weather_pm", "-")
    rain_am = region.get("rain_prob_am")
    rain_pm = region.get("rain_prob_pm")
    t_min = region.get("temp_min")
    t_max = region.get("temp_max")
    emoji = get_weather_emoji(weather_am)

    rain_am_str = f"{rain_am}%" if rain_am is not None else "-"
    rain_pm_str = f"{rain_pm}%" if rain_pm is not None else "-"
    temp_str = f"{t_min}°C / {t_max}°C" if t_min is not None and t_max is not None else "-"

    # 전체 예보 테이블 행 생성 (D+3 ~ D+10)
    forecasts = region.get("forecasts", [])
    rows = ""
    for fc in forecasts:
        day = fc.get("day", "")
        w_am = fc.get("weather_am", "-") or "-"
        w_pm = fc.get("weather_pm", "-") or "-"
        r_am = fc.get("rain_prob_am")
        r_pm = fc.get("rain_prob_pm")
        mn = fc.get("temp_min")
        mx = fc.get("temp_max")
        rows += (
            f"<tr>"
            f"<td>D+{day}</td>"
            f"<td>{w_am}</td>"
            f"<td>{w_pm}</td>"
            f"<td>{r_am if r_am is not None else '-'}%</td>"
            f"<td>{r_pm if r_pm is not None else '-'}%</td>"
            f"<td>{mn if mn is not None else '-'}°/{mx if mx is not None else '-'}°</td>"
            f"</tr>"
        )

    table_html = ""
    if rows:
        table_html = f"""
        <hr style="border-color:#ccc; margin:8px 0">
        <table style="font-size:11px; border-collapse:collapse; width:100%">
            <thead>
                <tr style="background:#e8f4f8; font-weight:bold">
                    <th>일</th><th>오전</th><th>오후</th>
                    <th>강수(AM)</th><th>강수(PM)</th><th>기온</th>
                </tr>
            </thead>
            <tbody>{rows}</tbody>
        </table>
        """

    return f"""
    <div style="font-family: 'Malgun Gothic', sans-serif; min-width:220px; padding:4px">
        <h4 style="margin:0 0 8px 0; color:#2c3e50">{emoji} {name}</h4>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:4px; font-size:12px">
            <div><b>오전 날씨</b><br>{weather_am or '-'}</div>
            <div><b>오후 날씨</b><br>{weather_pm or '-'}</div>
            <div><b>강수확률(오전)</b><br>{rain_am_str}</div>
            <div><b>강수확률(오후)</b><br>{rain_pm_str}</div>
        </div>
        <div style="margin-top:6px; font-size:12px">
            <b>기온 (최저/최고)</b>: {temp_str}
        </div>
        {table_html}
    </div>
    """


def add_forecast_to_map(base_map: folium.Map, summary_list: list[dict]) -> folium.Map:
    """예보 데이터를 지도 마커로 추가

    Args:
        base_map: folium 지도 객체
        summary_list: 구역별 예보 요약 리스트
    Returns:
        마커가 추가된 folium 지도
    """
    # 육상예보 레이어 (큰 원형 마커)
    land_layer = folium.FeatureGroup(name="중기육상예보", show=True)
    # 기온예보 레이어 (작은 마커)
    temp_layer = folium.FeatureGroup(name="중기기온예보", show=True)

    for region in summary_list:
        lat = region.get("latitude")
        lon = region.get("longitude")
        if lat is None or lon is None:
            continue

        region_type = region.get("region_type", "land")
        color = get_weather_color(region.get("weather_am"), region.get("rain_prob_am"))
        popup_html = build_popup_html(region)
        tooltip = f"{region.get('region_name', '')} | {region.get('weather_am', '-')}"

        if region_type == "land":
            folium.CircleMarker(
                location=[lat, lon],
                radius=28,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.55,
                weight=2,
                popup=folium.Popup(popup_html, max_width=320, lazy=True),
                tooltip=tooltip,
            ).add_to(land_layer)
        else:
            # 기온 기반 색상 (기온 구역)
            temp_color = get_temp_color(region.get("temp_max"))
            folium.CircleMarker(
                location=[lat, lon],
                radius=12,
                color=temp_color,
                fill=True,
                fill_color=temp_color,
                fill_opacity=0.75,
                weight=1.5,
                popup=folium.Popup(popup_html, max_width=320, lazy=True),
                tooltip=tooltip,
            ).add_to(temp_layer)

    land_layer.add_to(base_map)
    temp_layer.add_to(base_map)

    # 레이어 컨트롤 추가
    folium.LayerControl(collapsed=False).add_to(base_map)

    # Leaflet 네이티브 컨트롤로 범례 추가 (iframe 내부에 렌더링됨)
    legend = MapLegend(position="bottomleft")
    base_map.add_child(legend)

    return base_map
