import streamlit as st
import os
from typing import List, Dict, Any
from analyzer import analyze_code, get_ai_suggestions
from ui_components import (
    header_section,
    metric_kpi,
    multi_file_upload,
    progress_bar_with_status,
    security_badge,
    quality_ring_chart,
    timestamp_footer,
    achievement_banner,
    quality_display,
    confetti_fx,
    theme_toggle,
)
from core_analyzer import halstead_metrics, complexity_chart, security_scan, generate_text_report, suggest_refactor, aggregate_multi_file_analysis
from config import ACHIEVEMENTS, QUALITY_LEVELS

st.set_page_config(layout="wide", page_title="Pro Code Reviewer", page_icon="🔍")

def load_css():
    try:
        with open("static/style.css") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except:
        pass

def main():
    load_css()
    header_section()

    if "results" not in st.session_state:
        st.session_state.results = {}
    if "code" not in st.session_state:
        st.session_state.code = ""
    if "suggestions" not in st.session_state:
        st.session_state.suggestions = ""
    if "refactored_code" not in st.session_state:
        st.session_state.refactored_code = ""

    # Sidebar
    api_key = st.sidebar.text_input("OpenAI API Key", type="password")
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
    security = st.sidebar.checkbox("Security")
    style = st.sidebar.checkbox("Style")
    complexity = st.sidebar.checkbox("Complexity")
    if st.sidebar.button("Analyze"):
        st.session_state.results = analyze_code(st.session_state.code)
        st.session_state.suggestions = get_ai_suggestions(st.session_state.results, security, style, complexity) if os.getenv("OPENAI_API_KEY") else "Add API key"

    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["Editor", "Dashboard", "Multi-File", "Reports"])

    with tab1:
        st.session_state.code = st.text_area("Code", value=st.session_state.code, height=400)

    with tab2:
        if st.session_state.results:
            quality_display(st.session_state.results["score"])
            achievement_banner(st.session_state.results)
            col1, col2, col3 = st.columns(3)
            with col1:
                metric_kpi("Score", st.session_state.results.get("score", 0))
            with col2:
                metric_kpi("Complexity", st.session_state.results.get("complexity", 0))
            hal = halstead_metrics(st.session_state.code)
            fig = complexity_chart(st.session_state.results, hal)
            st.plotly_chart(fig)
            st.subheader("AI Suggestions")
            st.markdown(st.session_state.suggestions)
            if st.sidebar.button("Refactor"):
                issue = st.session_state.results.get("insights", ["generic"])[0]
                refactor_snip = suggest_refactor(st.session_state.code, issue)
                st.session_state.refactored_code = st.session_state.code + "\n\n" + refactor_snip
                st.code(st.session_state.refactored_code, language="python")
        st.download_button("Export Report", generate_text_report(st.session_state.results, st.session_state.suggestions, st.session_state.code, security_scan(st.session_state.code)), "report.txt")

    with tab3:
        files = multi_file_upload()
        if files:
            results_list = [analyze_code(f.getvalue().decode()) for f in files]
            agg = aggregate_multi_file_analysis(results_list)
            st.json(agg)
            quality_display(agg["avg_score"])
            from enhancements import benchmark_code
            bench = benchmark_code(st.session_state.code)
            st.json(bench)

    with tab4:
        st.header("Reports")
        if st.session_state.results:
            from enhancements import pdf_report, code_diff
            report_text = generate_text_report(st.session_state.results, st.session_state.suggestions, st.session_state.code, security_scan(st.session_state.code))
            pdf_report(report_text)
            if st.session_state.refactored_code:
                diff = code_diff(st.session_state.code, st.session_state.refactored_code)
                st.code(diff, language="diff")
        else:
            st.info("Analyze code first")

    timestamp_footer()

if __name__ == "__main__":
    main()
