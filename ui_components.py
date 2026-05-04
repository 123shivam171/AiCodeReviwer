"""
Pro Code Reviewer — ui_components.py
All reusable Streamlit UI widgets.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

import plotly.graph_objects as go
import streamlit as st

from config import ACHIEVEMENTS, QUALITY_LEVELS


# ──────────────────────────────────────────────
# HEADER
# ──────────────────────────────────────────────
def header_section(
    title: str = "Pro Code Reviewer",
    subtitle: str = "AI-Powered Code Analysis",
) -> None:
    """Render branded app header."""
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px">
            <span style="font-size:2rem">🔍</span>
            <div>
                <h2 style="margin:0;line-height:1.1">{title}</h2>
                <p style="margin:0;opacity:.65;font-size:.85rem">{subtitle}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()


# ──────────────────────────────────────────────
# METRIC KPI
# ──────────────────────────────────────────────
def metric_kpi(label: str, value: float, trend: str = "") -> None:
    """Render a single KPI metric tile."""
    st.metric(label.upper(), f"{value:.1f}", delta=trend or None)


# ──────────────────────────────────────────────
# ACHIEVEMENTS
# ──────────────────────────────────────────────
def achievement_banner(score: float) -> None:
    """Display unlocked achievement badges based on score."""
    unlocked = [a for a in ACHIEVEMENTS if score >= a["threshold"]]
    if not unlocked:
        return
    for ach in unlocked[:3]:
        st.success(f"{ach['emoji']} **{ach['title']}** — {ach['desc']}")


# ──────────────────────────────────────────────
# QUALITY DISPLAY
# ──────────────────────────────────────────────
def _quality_label(score: float) -> str:
    """Map a numeric score to its quality-level label."""
    for threshold in sorted(QUALITY_LEVELS.keys(), reverse=True):
        if score >= threshold:
            return QUALITY_LEVELS[threshold]
    return "Needs Work"


def quality_display(score: float) -> None:
    """Show score + derived quality label as a metric."""
    level = _quality_label(score)
    st.metric("Quality Score", f"{score:.1f}", level)


# keep old alias to avoid breaking callers
movie_rating_display = quality_display


# ──────────────────────────────────────────────
# SCORE GAUGE  (NEW)
# ──────────────────────────────────────────────
def score_gauge(score: float) -> go.Figure:
    """Render a Plotly gauge chart for a 0-100 score."""
    color = (
        "#2ecc71" if score >= 80
        else "#f39c12" if score >= 50
        else "#e74c3c"
    )
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        delta={"reference": 70, "valueformat": ".1f"},
        title={"text": "Overall Score", "font": {"size": 14}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1},
            "bar": {"color": color, "thickness": 0.3},
            "steps": [
                {"range": [0, 50],  "color": "#2d2d2d"},
                {"range": [50, 80], "color": "#3d3d3d"},
                {"range": [80, 100],"color": "#4d4d4d"},
            ],
            "threshold": {
                "line": {"color": "white", "width": 2},
                "thickness": 0.75,
                "value": score,
            },
        },
        number={"suffix": " / 100", "font": {"size": 28}},
    ))
    fig.update_layout(height=250, margin=dict(t=30, b=10, l=10, r=10),
                      paper_bgcolor="rgba(0,0,0,0)", font_color="white")
    return fig


# ──────────────────────────────────────────────
# ISSUE CARDS  (NEW)
# ──────────────────────────────────────────────
_SEVERITY_MAP = {
    "error": ("🔴", "error"),
    "warn":  ("🟡", "warning"),
    "info":  ("🔵", "info"),
}

def render_issue_cards(insights: List[str]) -> None:
    """Render a colour-coded card per insight string."""
    for insight in insights[:15]:
        lower = insight.lower()
        if any(w in lower for w in ("error", "except", "fail", "critical")):
            emoji, fn = _SEVERITY_MAP["error"]
        elif any(w in lower for w in ("warn", "todo", "fixme", "deprecated")):
            emoji, fn = _SEVERITY_MAP["warn"]
        else:
            emoji, fn = _SEVERITY_MAP["info"]

        getattr(st, fn)(f"{emoji} {insight}")


# ──────────────────────────────────────────────
# LANGUAGE SELECTOR  (NEW)
# ──────────────────────────────────────────────
_LANGUAGES = ["python", "javascript", "typescript", "java", "go", "rust", "c", "c++", "other"]

def language_selector() -> str:
    """Sidebar widget to pick the code language."""
    return st.selectbox("Language", _LANGUAGES, index=0)


# ──────────────────────────────────────────────
# MISC WIDGETS
# ──────────────────────────────────────────────
def confetti_fx() -> None:
    st.balloons()


def theme_toggle() -> bool:
    return st.sidebar.checkbox("☀️ Light Theme", value=False)


def multi_file_upload() -> List["st.UploadedFile"]:
    return st.file_uploader(
        "Upload Python files",
        type=["py"],
        accept_multiple_files=True,
        help="Analyse multiple files at once",
    )


def progress_bar_with_status(current: int, total: int, status: str) -> None:
    st.progress(current / max(total, 1))
    st.info(status)


def security_badge(score: float) -> str:
    badge = "✅ Secure" if score >= 80 else "⚠️ At Risk" if score >= 50 else "🚨 Vulnerable"
    return f"**{badge}** ({score:.0f} / 100)"


def quality_ring_chart(metrics: Dict[str, float]) -> go.Figure:
    """Donut chart of arbitrary metric dict."""
    fig = go.Figure(data=[go.Pie(
        labels=list(metrics.keys()),
        values=list(metrics.values()),
        hole=0.55,
        textinfo="label+percent",
        marker=dict(colors=["#2ecc71", "#3498db", "#e74c3c", "#f39c12"]),
    )])
    fig.update_layout(
        height=280,
        margin=dict(t=30, b=0, l=0, r=0),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        title=dict(text="📐 Metric Breakdown", font=dict(size=13)),
    )
    return fig


def timestamp_footer() -> None:
    st.divider()
    st.caption(f"⏱ Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")