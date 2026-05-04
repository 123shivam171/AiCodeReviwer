"""
Pro Code Reviewer — enhancements.py
Optional enhancement utilities: diff, benchmarking, and report export.
"""

from __future__ import annotations

import difflib
import timeit
from typing import Dict, Any

import streamlit as st

from core_analyzer import generate_text_report


# ──────────────────────────────────────────────
# DIFF
# ──────────────────────────────────────────────
def code_diff(old_code: str, new_code: str) -> str:
    """
    Return a unified diff string between two code strings.

    Args:
        old_code: Original source code.
        new_code: Modified source code.

    Returns:
        Unified diff as a single string, or an empty string if identical.
    """
    diff_lines = difflib.unified_diff(
        old_code.splitlines(),
        new_code.splitlines(),
        fromfile="original.py",
        tofile="refactored.py",
        lineterm="",
    )
    return "\n".join(diff_lines)


# ──────────────────────────────────────────────
# BENCHMARK
# ──────────────────────────────────────────────
def benchmark_code(
    code: str,
    num_runs: int = 10,
    repeat: int = 3,
) -> Dict[str, Any]:
    """
    Time code execution using :mod:`timeit`.

    Args:
        code:     Python source to benchmark.
        num_runs: Number of executions per repeat cycle.
        repeat:   Number of repeat cycles.

    Returns:
        Dict with ``avg_time`` (seconds), ``min_time``, ``max_time``,
        and raw ``times`` list.  On failure, returns ``{"error": <reason>}``.
    """
    try:
        timer = timeit.Timer(code)
        times = timer.repeat(repeat, num_runs)
        return {
            "avg_time": sum(times) / len(times),
            "min_time": min(times),
            "max_time": max(times),
            "times": times,
            "num_runs": num_runs,
            "repeat": repeat,
        }
    except SyntaxError as exc:
        return {"error": f"Syntax error — cannot benchmark: {exc}"}
    except Exception as exc:  # noqa: BLE001
        import traceback
        tb = traceback.format_exc()
        return {"error": f"Benchmark failed: {exc}", "traceback": tb[:500]}


# ──────────────────────────────────────────────
# REPORT EXPORT
# ──────────────────────────────────────────────
def pdf_report(report_text: str) -> None:
    """
    Offer the analysis report as a downloadable file.

    Attempts PDF generation via ``weasyprint``; falls back to plain text.

    Args:
        report_text: Pre-rendered text content of the report.
    """
    try:
        from weasyprint import HTML  # type: ignore

        html_content = f"<html><body><pre>{report_text}</pre></body></html>"
        pdf_bytes = HTML(string=html_content).write_pdf()
        st.download_button(
            label="⬇️ Download PDF Report",
            data=pdf_bytes,
            file_name="code_review_report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    except ImportError:
        st.download_button(
            label="⬇️ Download TXT Report",
            data=report_text,
            file_name="code_review_report.txt",
            mime="text/plain",
            use_container_width=True,
            help="Install `weasyprint` to enable PDF export",
        )
    except Exception as exc:  # noqa: BLE001
        st.error(f"Export failed: {exc}")
        st.download_button(
            label="⬇️ Download TXT (fallback)",
            data=report_text,
            file_name="code_review_report.txt",
            use_container_width=True,
        )