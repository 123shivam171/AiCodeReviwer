import ast
import json
import numpy as np
import os
import openai
from typing import Dict, Any, List
from datetime import datetime
import plotly.graph_objects as go
import re
from config import SECURITY_RULES, ML_PATTERNS


def security_scan(code: str) -> Dict[str, Any]:
    issues = []
    total_matches = 0

    for rule in SECURITY_RULES:
        matches = re.findall(rule["pattern"], code)
        total_matches += len(matches)
        for match in matches:
            issues.append(
                {
                    "line": 0,
                    "type": "security",
                    "message": rule["message"],
                    "severity": rule["severity"],
                }
            )

    score = max(0, 100 - total_matches * 5)
    return {"score": score, "issues": issues[:10], "total_issues": len(issues)}


def ml_pattern_detection(code: str) -> List[str]:
    """Detect ML/AI patterns using config."""
    patterns = []
    for kw in ML_PATTERNS:
        if kw in code.lower():
            patterns.append(f"🎓 ML Scene: {kw.upper()}")

    if any(word in code.lower() for word in ["train", "model.fit", "gradient"]):
        patterns.append("🚂 Training Montage Detected!")

    return patterns


def suggest_refactor(code: str, issue: str) -> str:
    """OpenAI-powered refactor for specific issue."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "# 🎬 Set OPENAI_API_KEY for AI refactor"

    try:
        client = openai.OpenAI(api_key=api_key)
        from config import DEFAULT_MODEL

        prompt = f"""Code Reviewer Refactor

Issue: {issue}
Code snippet: {code[:1000]}...

Provide **BEFORE/AFTER** code block for this fix.
Example format:
**{issue} Fix**
```python
# BEFORE
bad_code

# AFTER  
good_code
```
Concise refactor only!"""

        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400,
            temperature=0.1,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        return f"# Refactor ERROR: {str(e)}\n## Traceback:\n```\n{tb[:800]}\n``` # Fix: Check API key/connection"


def halstead_metrics(code: str) -> Dict[str, float]:
    if not code.strip():
        return {"volume": 0.0, "difficulty": 0.0, "effort": 0.0, "time": 0.0}

    try:
        tree = ast.parse(code)
        operators = 0
        operands = 0
        for node in ast.walk(tree):
            if isinstance(node, (ast.BinOp, ast.UnaryOp, ast.BoolOp)):
                operators += 1
            if isinstance(node, (ast.Name, ast.Constant)):
                operands += 1

        n1 = max(1, operators // 2)
        n2 = max(1, operands // 2)
        N1 = operators
        N2 = operands

        volume = (N1 + N2) * np.log2(n1 + n2 + 1e-10)
        difficulty = (n1 / 2.0) * (N2 / n2)
        effort = difficulty * volume
        time = effort / 18.0

        return {
            "volume": round(volume, 2),
            "difficulty": round(difficulty, 2),
            "effort": round(effort, 2),
            "time": round(time, 2),
        }
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        return {
            "volume": 0.0, "difficulty": 0.0, "effort": 0.0, "time": 0.0,
            "error": f"Halstead parse error: {str(e)}",
            "traceback": tb[:500]
        }


def complexity_chart(
    results: Dict[str, Any], halstead: Dict[str, float]
) -> go.Figure():
    fig = go.Figure()

    metrics = ["Complexity", "Lines", "Volume", "Difficulty"]
    values = [
        results.get("complexity", 0),
        results.get("lines", 0),
        halstead["volume"],
        halstead["difficulty"],
    ]

    fig.add_trace(
        go.Bar(
            x=metrics,
            y=values,
            marker_color=["#6366f1", "#10b981", "#f59e0b", "#ef4444"],
            text=[str(round(v, 1)) for v in values],
            textposition="auto",
        )
    )

    fig.update_layout(title="Code Quality Dashboard", height=400, showlegend=False)
    return fig


def generate_text_report(
    results: Dict[str, Any], suggestions: str, code: str, security: Dict[str, Any]
) -> str:
    report = f"""Code Review Report
====================
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

Rating: {results.get('codeflix_rating', {}).get('rating', 'TBD')}

Metrics:
- Score: {results.get("score", 0)}
- Complexity: {results.get("complexity", 0)}
- Lines: {results.get("lines", 0)}
- Security: {security.get("score", 0)}%

Notes:
{chr(10).join(results.get("insights", []))}

Suggestions:
{suggestions}

Security Issues ({security.get("total_issues", 0)}):
"""
    for issue in security.get("issues", []):
        report += f"- [{issue["severity"]}] {issue["message"]}\n"

    return report


def aggregate_multi_file_analysis(results_list: list[dict[str, any]]) -> dict[str, any]:
    """Aggregate analysis for multi-file uniqueness."""
    if not results_list:
        return {"avg_score": 0, "insights": []}

    avg_score = sum(r.get("score", 0) for r in results_list) / len(results_list)
    combined_insights = []
    for r in results_list:
        combined_insights.extend(r.get("insights", [])[:3])  # Top 3 per file
    combined_insights = list(dict.fromkeys(combined_insights))[:15]  # Unique top 15

    return {
        "avg_score": round(avg_score, 2),
        "total_files": len(results_list),
        "insights": combined_insights,
        "avg_rating": (
            "Excellent"
            if avg_score > 85
            else "Good" if avg_score > 70 else "Needs Review"
        ),
    }
