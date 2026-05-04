"""
Pro Code Reviewer — app.py
Enhanced + Fixed Version
"""

import os
import streamlit as st
from typing import Tuple

# Core
from analyzer import analyze_code, get_ai_suggestions
from core_analyzer import (
    security_scan,
    suggest_refactor,
    aggregate_multi_file_analysis,
    generate_text_report,
)

# UI
from ui_components import (
    header_section,
    metric_kpi,
    achievement_banner,
    quality_display,
    confetti_fx,
    theme_toggle,
    multi_file_upload,
    timestamp_footer,
)

# Enhancements
from enhancements import code_diff, benchmark_code, pdf_report

# ──────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────
st.set_page_config(
    layout="wide",
    page_title="Pro Code Reviewer",
    page_icon="🔍",
)

# ──────────────────────────────────────────────
# LOAD CSS (FIXED PATH)
# ──────────────────────────────────────────────
def load_assets():
    css_path = os.path.join("static", "style.css")

    if os.path.exists(css_path):
        with open(css_path, encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# LIVE BACKGROUND
# ──────────────────────────────────────────────
def live_background():
    """Inject live animated background (aurora + particles) into the main DOM."""
    js_path = os.path.join("static", "dashboard.js")

    bg_html = """
    <div class="live-bg"></div>
    <div class="live-bg-orb orb-1"></div>
    <div class="live-bg-orb orb-2"></div>
    <div class="live-bg-orb orb-3"></div>
    <div class="live-bg-orb orb-4"></div>
    <div class="live-bg-orb orb-5"></div>
    <div class="star star-1"></div>
    <div class="star star-2"></div>
    <div class="star star-3"></div>
    <div class="star star-4"></div>
    <div class="star star-5"></div>
    <div class="star star-6"></div>
    <div class="star star-7"></div>
    <div class="star star-8"></div>
    <div class="shooting-star"></div>
    """
    st.markdown(bg_html, unsafe_allow_html=True)

    if os.path.exists(js_path):
        with open(js_path, encoding="utf-8") as f:
            js_code = f.read()
        st.markdown(f"<script>{js_code}</script>", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# SESSION STATE
# ──────────────────────────────────────────────
def init_state():
    defaults = {
        "code": "",
        "results": {},
        "analysis_done": False,
        "suggestions": "",
        "refactored_code": "",
        "security_results": {},
        "benchmark_results": {},
        "history": [],
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)

# ──────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────
def sidebar_panel() -> Tuple:

    with st.sidebar:
        st.title("⚙️ Control Panel")

        api_key = st.text_input("🔑 OpenAI API Key", type="password")
        groq_key = st.text_input("🔑 Groq API Key", type="password", help="For code generation (gsk_...)")

        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key
            st.success("OpenAI Connected")

        if groq_key:
            os.environ["GROQ_API_KEY"] = groq_key
            st.success("Groq Connected")

        st.divider()

        security = st.checkbox("🔐 Security Scan", True)
        style = st.checkbox("🎨 Style Check", True)
        complexity = st.checkbox("🧠 Complexity", True)
        benchmark = st.checkbox("⚡ Benchmark", True)
        typecheck = st.checkbox("🔤 Type Check", True)

        theme_toggle()

        analyze_btn = st.button("🚀 Run Analysis", use_container_width=True)

    return analyze_btn, security, style, complexity, benchmark, typecheck

# ──────────────────────────────────────────────
# ANALYSIS ENGINE
# ──────────────────────────────────────────────
def run_analysis(security, style, complexity, benchmark, typecheck):

    code = st.session_state.code.strip()

    if not code:
        st.error("❌ Please paste code first.")
        return

    with st.spinner("🔍 Analyzing code..."):

        results = analyze_code(code)
        st.session_state.results = results
        st.session_state.analysis_done = True

        if security:
            st.session_state.security_results = security_scan(code)

        if benchmark:
            st.session_state.benchmark_results = benchmark_code(code)

        # Optional Type Check (safe fallback)
        if typecheck:
            from analyzer import type_check
            type_results = type_check(code)
            results["type_check"] = type_results

        # Save history
        from datetime import datetime
        st.session_state.history.append({
            "score": results.get("score", 0),
            "time": datetime.now().strftime("%H:%M:%S")
        })

        # AI Suggestions
        if os.getenv("OPENAI_API_KEY"):
            st.session_state.suggestions = get_ai_suggestions(
                results, security, style, complexity
            )
        else:
            st.session_state.suggestions = "⚠️ Add API key for AI suggestions"

# ──────────────────────────────────────────────
# DASHBOARD
# ──────────────────────────────────────────────
def dashboard_tab():

    results = st.session_state.results

    if not results:
        st.info("Run analysis first")
        return

    # NEW: Error Check Feature
    if results.get("error", False):
        st.error("🚨 CODE HAS ERRORS")
        st.metric("Status", "ERROR", delta="⚠️ Detected")
        
        error_type = results.get("error_type", "Unknown")
        st.subheader(f"Error Type: {error_type}")
        
        if "line" in results:
            st.error(f"Line: {results['line']}, Col: {results.get('column', '?')}")
            if "offending_line" in results:
                st.code(results["offending_line"], language="python")
        
        st.subheader("Details")
        from ui_components import render_issue_cards
        render_issue_cards(results.get("insights", []))
        
        if "traceback" in results:
            with st.expander("Full Traceback"):
                st.code(results["traceback"])
        
        st.divider()
        st.info("✅ Fixed the code and re-analyze!")
        return  # Skip normal dashboard for errors

    score = results.get("score", 0)

    st.header("📊 Code Quality Dashboard")

    # Hero
    col1, col2 = st.columns([2, 1])
    col1.metric("Score", f"{score}/100")
    col2.progress(score / 100)

    # KPI Cards
    col1, col2, col3 = st.columns(3)
    col1.metric("Lines", results.get("lines", 0))
    col2.metric("Functions", results.get("functions", 0))
    col3.metric("Complexity", results.get("complexity", 0))

    # NEW: Charts - Left bar, Right pie
    import plotly.graph_objects as go
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("📊 Metrics Bar")
        metrics_bar = {
            "Lines": results.get("lines", 0),
            "Functions": results.get("functions", 0),
            "Complexity": results.get("complexity", 0)
        }
        fig_bar = go.Figure(data=[
            go.Bar(x=list(metrics_bar.keys()), y=list(metrics_bar.values()), marker_color=['#3498db', '#2ecc71', '#e74c3c'])
        ])
        fig_bar.update_layout(height=300, showlegend=False, xaxis_title="Metrics", yaxis_title="Count")
        st.plotly_chart(fig_bar, use_container_width=True)
    
    with col_right:
        st.subheader("🥧 Code Quality Pie")
        pie_metrics = {
            "Lines": results.get("lines", 0) * 0.1,
            "Functions": results.get("functions", 0) * 10,
            "ML Patterns": results.get("ml_patterns", 0) * 5,
            "Complexity": results.get("complexity", 0)
        }
        from ui_components import quality_ring_chart
        fig_pie = quality_ring_chart(pie_metrics)
        st.plotly_chart(fig_pie, use_container_width=True)

    # Achievement Banner
    achievement_banner(score)

    # Quality Label
    quality_display(score)

    st.divider()

    # Insights
    st.subheader("🚨 Issues")
    from ui_components import render_issue_cards
    render_issue_cards(results.get("insights", []))

    st.divider()

    # AI Suggestions
    st.subheader("🤖 AI Suggestions")
    st.write(st.session_state.suggestions)

# ──────────────────────────────────────────────
# REFACTOR
# ──────────────────────────────────────────────
def refactor_tab():

    if not st.session_state.analysis_done:
        st.info("Run analysis first")
        return

    if st.button("✨ Refactor Code"):

        # Free refactor - static improvements + mock AI
        import random
        refactor_types = ["performance", "readability", "security"]
        issue_type = random.choice(refactor_types)
        
        new_code = suggest_refactor(
            st.session_state.code,
            f"improve {issue_type}"
        )
        
        if "Set OPENAI_API_KEY" in new_code:
            # Fallback free refactor template
            new_code = f"""# 🎬 FREE AI-FREE REFACTOR ({issue_type.upper()})
# Paste your API key for full OpenAI, or use this template

def improved_{random.randint(1000,9999)}(input_data):
    \"\"\"
    {issue_type.title()} optimized version
    \"\"\"
    # Add type hints
    input_data: str
    
    # Example improvements:
    # 1. Added docstring
    # 2. Type hints
    # 3. List comprehension
    # 4. Early return pattern
    # 5. Context manager
    
    if not input_data:
        return []
    
    # Refactored logic here
    result = [line.strip() for line in input_data.splitlines() if line.strip()]
    return result

# Usage:
# result = improved_function(your_data)
"""
        
        st.session_state.refactored_code = new_code
        confetti_fx()
        
        st.success("✨ Refactor complete! (Free mode active - add OpenAI key for full AI)")
        st.info("💡 Get free OpenAI API: https://platform.openai.com/api-keys")

    if st.session_state.refactored_code:
        st.subheader("Diff")
        diff = code_diff(
            st.session_state.code,
            st.session_state.refactored_code
        )
        st.code(diff)

# ──────────────────────────────────────────────
# MULTI FILE
# ──────────────────────────────────────────────
def multi_file_tab():

    files = multi_file_upload()

    if files:
        results = [
            analyze_code(f.getvalue().decode())
            for f in files
        ]

        st.success("Files analyzed!")

        agg = aggregate_multi_file_analysis(results)
        st.json(agg)

# ──────────────────────────────────────────────
# REPORT
# ──────────────────────────────────────────────
def report_tab():

    if not st.session_state.results:
        st.info("Run analysis first")
        return

    report = generate_text_report(
        st.session_state.results,
        st.session_state.suggestions,
        st.session_state.code,
        st.session_state.security_results,
    )

    st.download_button("⬇️ Download Report", report)

# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────
def main():

    load_assets()
    live_background()
    init_state()
    header_section()

    analyze_btn, security, style, complexity, benchmark, typecheck = sidebar_panel()

    st.session_state.code = st.text_area(
        "📝 Paste your code here",
        height=300
    )

    code_prompt = st.text_area("✨ Code Generation Prompt (Groq)", placeholder="Write Python code for binary search", height=100)

    if st.button("🎯 Generate Code", use_container_width=True):
        if os.getenv("GROQ_API_KEY"):
            from analyzer import get_code_suggestion
            generated = get_code_suggestion(code_prompt)
            st.session_state.code = generated
            st.success("Code generated!")
        else:
            st.error("Set Groq API key")

    if analyze_btn:
        run_analysis(security, style, complexity, benchmark, typecheck)

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Dashboard", "Refactor", "Multi File", "Report"]
    )

    with tab1:
        dashboard_tab()

    with tab2:
        refactor_tab()

    with tab3:
        multi_file_tab()

    with tab4:
        report_tab()

    timestamp_footer()


if __name__ == "__main__":
    main()
