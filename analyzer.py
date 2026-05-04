import ast
import json
import os
import traceback
from typing import Dict, Any, List, Optional, Tuple

import openai
from core_analyzer import ml_pattern_detection, suggest_refactor
from config import ML_PATTERNS, QUALITY_LEVELS, ACHIEVEMENTS, MOVIE_RATINGS, ML_ANALOGIES, GROQ_API_KEY, GROQ_BASE_URL, GROQ_MODEL


def _extract_syntax_error_info(e: SyntaxError) -> Dict[str, Any]:
    """Return structured info from a SyntaxError."""
    return {
        "message": getattr(e, "msg", str(e)),
        "line": getattr(e, "lineno", None),
        "column": getattr(e, "offset", None),
        "offending_line": (getattr(e, "text", "") or "").rstrip("\n"),
    }


def _extract_traceback_line(tb_str: str) -> Optional[int]:
    """
    Best-effort: parse a traceback string to find the most relevant user code line number.
    Looks for patterns like 'File "<string>", line N' or 'File "..., line N'.
    """
    import re

    m = re.search(r'File ".*", line (\d+)', tb_str)
    if m:
        try:
            return int(m.group(1))
        except Exception:
            return None
    m2 = re.search(r'line (\d+), in', tb_str)
    if m2:
        try:
            return int(m2.group(1))
        except Exception:
            return None
    return None


def type_check(code: str) -> Dict[str, Any]:
    """
    Simple AST-based static type checking for common type issues.
    Detects missing hints and a few naive mismatches.
    Returns a structured dict with lists of errors/warnings and a score.
    """
    type_errors: List[str] = []
    type_warnings: List[str] = []
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not node.returns:
                    type_warnings.append(f"Function '{node.name}' missing return type hint")
                for arg in node.args.args:
                    if not arg.annotation:
                        type_warnings.append(f"Param '{arg.arg}' in '{node.name}' missing type hint")
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                # Simple type inconsistency check (basic heuristic)
                if isinstance(node, ast.Assign) and len(node.targets) == 1:
                    target = node.targets[0]
                    value = node.value
                    if isinstance(target, ast.Name) and isinstance(value, ast.Constant):
                        # Heuristic: variable name suggests str but value is numeric
                        if isinstance(value.value, (int, float)) and "str" in target.id.lower():
                            type_errors.append(
                                f"Type mismatch: variable '{target.id}' assigned number but name suggests str"
                            )
                        if isinstance(value.value, str) and ("num" in target.id.lower() or "count" in target.id.lower()):
                            type_warnings.append(
                                f"Suspicious assignment: variable '{target.id}' assigned string but name suggests numeric"
                            )
    except SyntaxError as se:
        # Return structured empty result but include syntax info for UI
        info = _extract_syntax_error_info(se)
        return {
            "type_errors": [],
            "type_warnings": [],
            "count": 0,
            "insights": [f"SyntaxError: {info['message']} at line {info['line']}"],
            "syntax_error": info,
            "score": 0,
        }
    except Exception:
        tb = traceback.format_exc()
        return {
            "type_errors": [],
            "type_warnings": [],
            "count": 0,
            "insights": [f"Type check failed: {str(tb).splitlines()[-1]}"],
            "traceback": tb,
            "score": 0,
        }

    insights = type_errors + [f"⚠️ {w}" for w in type_warnings]
    score = max(0, 100 - len(type_errors + type_warnings) * 5)
    return {
        "type_errors": type_errors,
        "type_warnings": type_warnings,
        "count": len(type_errors),
        "insights": insights,
        "score": score,
    }


def _compute_cyclomatic(tree: ast.AST) -> int:
    """Simple cyclomatic complexity estimator by counting branching constructs."""
    complexity = 1
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.For, ast.While, ast.With, ast.Assert, ast.BoolOp, ast.Try)):
            complexity += 1
        # Count boolean operators as additional paths
        if isinstance(node, ast.BoolOp):
            complexity += max(0, len(node.values) - 1)
    return complexity


def analyze_code(code: str) -> Dict[str, Any]:
    """
    Advanced CodeFlix analysis with ML patterns & dynamic insights.
    Returns a structured dict. On syntax/runtime errors, returns error info with traceback.
    """
    if not code or not code.strip():
        return {
            "score": 0,
            "complexity": 0,
            "insights": ["No code provided - roll film! 🎥"],
            "cyclomatic": 0,
            "error": False,
        }

    try:
        tree = ast.parse(code)

        # Cyclomatic complexity
        complexity = _compute_cyclomatic(tree)

        # Lines of code & score
        lines = len(code.splitlines())
        # Count top-level function defs (module.body)
        functions = sum(1 for node in tree.body if isinstance(node, ast.FunctionDef))
        score = max(0, 100 - lines * 0.5 - complexity * 2)

        # Dynamic insights
        insights: List[str] = []
        try:
            ml_patterns = ml_pattern_detection(code)
            if isinstance(ml_patterns, list):
                insights.extend(ml_patterns)
            else:
                # If ml_pattern_detection returns a dict or string, normalize
                insights.append(str(ml_patterns))
        except Exception:
            # If ML detection fails, continue but note it
            insights.append("ML pattern detection failed (non-fatal)")

        insights.append(f"Functions: {functions} top-level defs")
        insights.append(f"Lines: {lines} total")

        if functions == 0:
            insights.append("No functions - add some! 📝")
        if lines > 100:
            insights.append(f"Long script ({lines} lines) - split files")
        if complexity > 10:
            insights.append(
                f"Complexity {complexity}: {complexity - 1} branches/loops. Why high: More paths = harder tests. Target <8."
            )
        if "recursion" in code.lower():
            insights.append("Recursion detected. Why difficulty: Stack risk. Fix: memoization.")

        # Quality level (QUALITY_LEVELS expected to be dict threshold->label)
        try:
            # sort thresholds descending and pick first where score >= threshold
            rating_text = next(
                (level for threshold, level in sorted(QUALITY_LEVELS.items(), reverse=True) if score >= threshold),
                "Critical",
            )
        except Exception:
            rating_text = "Unknown"

        insights.append(f"Quality: {rating_text} ({score:.0f}/100)")

        # Achievements: ACHIEVEMENTS expected to be list of dicts with 'threshold' and 'title'
        unlocked: List[str] = []
        try:
            for a in ACHIEVEMENTS:
                thr = a.get("threshold", 1000)
                if score >= thr:
                    unlocked.append(a.get("title", "Achievement"))
        except Exception:
            # ignore if ACHIEVEMENTS malformed
            pass

        if unlocked:
            insights.append(f"🏆 Unlocked: {', '.join(unlocked[:2])}")
        else:
            insights.append("💎 Earn achievements with higher score!")

        # Movie theme
        try:
            # MOVIE_RATINGS expected to be dict threshold->rating dict
            movie_rating = next((r for s, r in MOVIE_RATINGS.items() if score >= s), None)
            if not movie_rating:
                # fallback to first or default
                movie_rating = MOVIE_RATINGS.get(0, {"rating": "Indie"})
            insights.append(f"🎥 CodeFlix: {movie_rating.get('rating', 'Indie')}")
        except Exception:
            insights.append("🎥 CodeFlix: Unknown")

        try:
            analogy = next((a for s, a in ML_ANALOGIES.items() if score >= s), "Indie Film")
            insights.append(f"Like: {analogy}")
        except Exception:
            insights.append("Like: Indie Film")

        # Type checking integration (non-fatal)
        try:
            type_results = type_check(code)
            if type_results.get("count", 0) > 0:
                insights.append(f"Type issues: {type_results['count']} found")
        except Exception:
            type_results = {"error": True, "message": "Type check failed"}

        return {
            "score": round(score, 2),
            "complexity": complexity,
            "lines": lines,
            "functions": functions,
            "ml_patterns": len(ml_patterns) if isinstance(ml_patterns, list) else (1 if ml_patterns else 0),
            "insights": insights[:12],  # Limit
            "quality": rating_text,
            "achievements": unlocked,
            "type_check": type_results,
            "error": False,
        }

    except SyntaxError as e:
        info = _extract_syntax_error_info(e)
        tb = traceback.format_exc()
        return {
            "score": 0,
            "insights": [f"Syntax Error at line {info['line']} col {info['column']}: {info['message']}"],
            "error": True,
            "error_type": "SyntaxError",
            "line": info["line"],
            "column": info["column"],
            "offending_line": info["offending_line"],
            "traceback": tb,
        }
    except Exception as e:
        tb = traceback.format_exc()
        # Try to extract a likely line number from the traceback
        likely_line = _extract_traceback_line(tb)
        return {
            "score": 0,
            "insights": [f"Runtime Error: {str(e)}"],
            "error": True,
            "error_type": type(e).__name__,
            "message": str(e),
            "traceback": tb,
            "likely_line": likely_line,
        }


def get_ai_suggestions(
    results: Dict[str, Any],
    enable_security: bool,
    enable_style: bool,
    enable_complexity: bool,
    api_key: Optional[str] = None,
) -> str:
    """
    Request AI suggestions from OpenAI. Returns a plain text response.
    If OPENAI_API_KEY is not set, returns an explanatory string.
    This function is defensive: it catches OpenAI errors and returns readable messages.
    """
    # Prefer explicit api_key param, fallback to env var
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "Set OPENAI_API_KEY for AI suggestions"

    try:
        # Use the modern OpenAI client if available; this code assumes openai.OpenAI exists.
        # If your environment uses a different client, adapt accordingly.
        client = openai.OpenAI(api_key=api_key)
        model = "gpt-4o-mini"

        # Build a concise prompt that includes only the most relevant parts of results
        prompt_payload = {
            "metrics": results.get("score"),
            "quality": results.get("quality"),
            "top_insights": results.get("insights", [])[:6],
            "type_check_summary": results.get("type_check", {}),
            "enable_security": enable_security,
            "enable_style": enable_style,
            "enable_complexity": enable_complexity,
        }

        prompt = "Pro Code Reviewer AI. Write Python code for binary search"

        # Use chat completions endpoint
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800,
        )

        # Defensive access to response content
        try:
            # Newer client shapes: response.choices[0].message.content
            content = response.choices[0].message.content
        except Exception:
            # Fallback for other shapes
            content = getattr(response, "text", None) or json.dumps(response, default=str)

        return content

    except Exception as e:
        tb = traceback.format_exc()
        # If it's an OpenAI-specific error, include its class name
        err_type = type(e).__name__
        # Truncate traceback to keep message concise
        tb_snippet = tb[:2000]
        return f"🤖 AI Error ({err_type}): {str(e)}\n\nTraceback (truncated):\n{tb_snippet}"


def get_code_suggestion(prompt: str, api_key: Optional[str] = None) -> str:
    """
    Generate code using Groq API based on user prompt (e.g., 'Write Python code for binary search').
    Uses config settings or env var for key.
    """
    api_key = api_key or GROQ_API_KEY or os.getenv("GROQ_API_KEY")
    if not api_key or (api_key.startswith("gsk_") and len(api_key) < 10):  # Placeholder check
        return "Set full GROQ_API_KEY in config.py or env (starts with gsk_... full key)"
    
    try:
        client = openai.OpenAI(
            api_key=api_key,
            base_url=GROQ_BASE_URL
        )
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Groq API Error: {str(e)}"

