import streamlit as st
from core_analyzer import generate_text_report
import difflib
import timeit

def code_diff(old_code: str, new_code: str):
    diff = difflib.unified_diff(old_code.splitlines(), new_code.splitlines(), lineterm='')
    return '\\n'.join(diff)

def benchmark_code(code: str, num_runs: int = 10):
    try:
        timer = timeit.Timer(code)
        times = timer.repeat(3, num_runs)
        return {"avg_time": sum(times)/len(times), "times": times}
    except:
        return {"avg_time": 0, "error": "Benchmark failed"}

def pdf_report(report_text: str):
    st.info("PDF requires weasyprint - using TXT fallback")
    st.download_button("Download Report TXT", report_text, "report.txt", use_container_width=True)
