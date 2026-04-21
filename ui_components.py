from typing import List, Dict, Any
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go
from datetime import datetime
from config import ACHIEVEMENTS, QUALITY_LEVELS

def header_section(title: str = "Pro Code Reviewer", subtitle: str = "AI-Powered Code Analysis") -> None:
    st.markdown(f"### {title}")
    st.caption(subtitle)

def metric_kpi(label: str, value: float, trend: str = "") -> None:
    st.metric(label.upper(), f"{value:.1f}", delta=trend)

def achievement_banner(results: Dict[str, Any]) -> None:
    score = results.get("score", 0)
    unlocked = [ach for ach in ACHIEVEMENTS if score >= ach["threshold"]]
    if unlocked:
        for ach in unlocked[:3]:
            st.success(f"{ach['emoji']} {ach['title']} - {ach['desc']}")

def quality_display(score: float) -> None:
    level = next((l for s, l in QUALITY_LEVELS.items() if score >= s), "Needs Work")
    st.metric("Quality Score", f"{score:.1f}", level)

def movie_rating_display(score: float) -> None:
    level = next((l for s, l in QUALITY_LEVELS.items() if score >= s), "Needs Work")
    st.metric("Quality Score", f"{score:.1f}", level)

def confetti_fx():
    st.balloons()

def theme_toggle() -> bool:
    return st.sidebar.checkbox("Light Theme", value=False)

def multi_file_upload() -> List["st.UploadedFile"]:
    return st.file_uploader("Upload files", type=["py"], accept_multiple_files=True)

def progress_bar_with_status(current: int, total: int, status: str) -> None:
    st.progress(current / total)
    st.info(status)

def security_badge(score: float) -> str:
    badge = "Secure" if score >= 80 else "Vulnerable"
    return f"**{badge}** ({score:.0f}%)"

def quality_ring_chart(metrics: Dict[str, float]) -> go.Figure:
    fig = go.Figure(data=[go.Pie(labels=list(metrics.keys()), values=list(metrics.values()), hole=0.6)])
    fig.update_layout(height=300)
    return fig

def timestamp_footer():
    st.caption(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
