import ast
import json
import os
from typing import Dict, Any, List
import openai
from core_analyzer import ml_pattern_detection, suggest_refactor
from config import ML_PATTERNS, QUALITY_LEVELS, ACHIEVEMENTS, MOVIE_RATINGS, ML_ANALOGIES

def analyze_code(code: str) -> Dict[str, Any]:
    """Advanced CodeFlix analysis with ML patterns & dynamic insights."""
    if not code.strip():
        return {
            "score": 0,
            "complexity": 0,
            "insights": ["No code provided - roll film! 🎥"],
            "cyclomatic": 0,
        }

    try:
        tree = ast.parse(code)

        # Cyclomatic complexity
        complexity = 1
        for node in ast.walk(tree):
            if isinstance(
                node, (ast.If, ast.For, ast.While, ast.With, ast.Assert, ast.BoolOp)
            ):
                complexity += 1

        # Lines of code & score
        lines = len(code.splitlines())
        functions = sum(1 for node in tree.body if isinstance(node, ast.FunctionDef))
        score = max(0, 100 - lines * 0.5 - complexity * 2)

        # Dynamic insights
        insights = []
        ml_patterns = ml_pattern_detection(code)
        insights.extend(ml_patterns)
        
        insights.append(f"Functions: {functions} top-level defs")
        insights.append(f"Lines: {lines} total")
        
        if functions == 0:
            insights.append("No functions - add some! 📝")
        if lines > 100:
            insights.append(f"Long script ({lines} lines) - split files")
        if complexity > 10:
            insights.append(f"Complexity {complexity}: {complexity-1} branches/loops. Why high: More paths = harder tests. Target <8.")
        if "recursion" in code.lower():
            insights.append("Recursion detected. Why difficulty: Stack risk. Fix: memoization.")

        # Quality level
        rating_text = next((level for threshold, level in sorted(QUALITY_LEVELS.items(), reverse=True) if score >= threshold), "Critical")
        insights.append(f"Quality: {rating_text} ({score:.0f}/100)")

        # Achievements
        unlocked = [a['title'] for a in ACHIEVEMENTS if score >= a['threshold']]
        if unlocked:
            insights.append(f"🏆 Unlocked: {', '.join(unlocked[:2])}")
        else:
            insights.append("💎 Earn achievements with higher score!")

        # Movie theme
        movie_rating = next((r for s, r in MOVIE_RATINGS.items() if score >= s), MOVIE_RATINGS[0])
        insights.append(f"🎥 CodeFlix: {movie_rating['rating']}")

        analogy = next((a for s, a in ML_ANALOGIES.items() if score >= s), "Indie Film")
        insights.append(f"Like: {analogy}")

        return {
            "score": round(score, 2),
            "complexity": complexity,
            "lines": lines,
            "functions": functions,
            "ml_patterns": len(ml_patterns),
            "insights": insights[:12],  # Limit
            "quality": rating_text,
            "achievements": unlocked,
        }
    except SyntaxError as e:
        return {
            "score": 0,
            "insights": [f"Syntax Error: {str(e)}"],
            "error": True,
        }

def get_ai_suggestions(results: Dict[str, Any], enable_security: bool, enable_style: bool, enable_complexity: bool) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "Set OPENAI_API_KEY for AI suggestions"

    try:
        client = openai.OpenAI(api_key=api_key)
        model = "gpt-4o-mini"

        prompt = f"""Pro Code Reviewer AI.

Metrics: {json.dumps(results, indent=2)}

Give 3 actionable fixes with before/after code examples. Explain why.

Be concise."""

        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"AI error: {str(e)}"

