"""Pro Code Reviewer Configuration."""

from typing import Dict, Any, List

COMPLEXITY_HIGH = 15
LINES_THRESHOLD = 100
SCORE_PASS = 70

DEFAULT_MODEL = "gpt-4o-mini"
GROQ_API_KEY = "gsk_"  # Replace with your full Groq API key or use os.getenv("GROQ_API_KEY")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_MODEL = "llama-3.3-70b"
MAX_TOKENS = 400
TEMPERATURE = 0.2

SECURITY_RULES: List[Dict[str, Any]] = [
    {"pattern": r"eval\s*\(", "severity": "CRITICAL", "message": "Avoid eval()"},
    {"pattern": r"exec\s*\(", "severity": "CRITICAL", "message": "Avoid exec()"},
    {"pattern": r"\binput\s*\(", "severity": "HIGH", "message": "Sanitize input()"},
    {"pattern": r"\bopen\s*\(", "severity": "MEDIUM", "message": "Use 'with' for files"},
    {"pattern": r"pickle\.(load|loads|dump|dumps)", "severity": "CRITICAL", "message": "Avoid pickle"},
    {"pattern": r"os\.system\s*\(", "severity": "HIGH", "message": "Avoid os.system"},
    {"pattern": r"subprocess\.(call|check_call|run|check_output)", "severity": "HIGH", "message": "Sanitize subprocess"},
    {"pattern": r"SELECT.*FROM", "severity": "MEDIUM", "message": "SQL Injection risk"},
    {"pattern": r"__import__\s*\(", "severity": "HIGH", "message": "Avoid dynamic imports"},
    {"pattern": r"globals\s*\(\)", "severity": "MEDIUM", "message": "Avoid globals()"},
]

QUALITY_WEIGHTS = {"complexity": 0.3, "lines": 0.2, "functions": 0.2, "security": 0.3}

THEME_CONFIG = {
    "dark": {"primary": "#667eea", "secondary": "#764ba2"},
    "light": {"primary": "#4299e1", "secondary": "#3182ce"},
}

ACHIEVEMENTS = [
    {"id": "perfect", "threshold": 95, "emoji": "🏆", "title": "Perfect", "desc": "Flawless"},
    {"id": "secure", "threshold": 90, "emoji": "🛡️", "title": "Secure", "desc": "Safe"},
    {"id": "efficient", "threshold": 80, "emoji": "⭐⭐⭐⭐", "title": "Efficient", "desc": "Good"},
    {"id": "optimized", "threshold": 85, "emoji": "⚡", "title": "Optimized", "desc": "Fast"},
    {"id": "modular", "threshold": 70, "emoji": "🔧", "title": "Modular", "desc": "Structured"},
    {"id": "recursion", "threshold": 0, "emoji": "♾️", "title": "Recursion", "desc": "Advanced"},
    {"id": "ml", "threshold": 85, "emoji": "🤖", "title": "ML Ready", "desc": "Patterns found"},
]

QUALITY_LEVELS = {
    90: "Excellent ⭐⭐⭐⭐⭐",
    80: "Good ⭐⭐⭐⭐",
    70: "Average ⭐⭐⭐",
    60: "Fair ⭐⭐",
    50: "Poor ⭐",
    0: "Critical",
}

MOVIE_RATINGS = {
    90: {"rating": "Blockbuster 🎉", "emoji": "⭐⭐⭐⭐⭐"},
    80: {"rating": "Critics' Choice 🔥", "emoji": "⭐⭐⭐⭐"},
    70: {"rating": "Solid Matinee 👌", "emoji": "⭐⭐⭐"},
    60: {"rating": "Rentable 📺", "emoji": "⭐⭐"},
    50: {"rating": "Skip It 😕", "emoji": "⭐"},
    0: {"rating": "Direct-to-VHS 💤", "emoji": "⭐0"},
}

ML_ANALOGIES = {
    95: "The Godfather - Timeless masterpiece",
    90: "Inception - Mind-bending complexity",
    85: "Pulp Fiction - Non-linear brilliance",
    80: "The Matrix - Reality-warping innovation",
    70: "Fight Club - Twist ending potential",
    60: "The Room - Cult following needs polish",
    50: "Sharknado - Bold but chaotic",
}

ML_PATTERNS = ['torch', 'tensorflow', 'sklearn', 'pandas', 'numpy', 'model.fit', 'train']

