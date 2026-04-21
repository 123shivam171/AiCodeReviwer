import pytest
from analyzer import analyze_code
from enhancements import halstead_metrics


def test_analyze_code_syntax_error():
    code = "def invalid(): blah"
    result = analyze_code(code)
    assert result["error"] is True
    assert "Syntax error" in result["insights"][0]


def test_halstead_metrics():
    code = "def simple(): pass"
    metrics = halstead_metrics(code)
    assert metrics["volume"] >= 0
    assert "difficulty" in metrics


def test_complexity_calculation():
    code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
"""
    result = analyze_code(code)
    assert result["complexity"] > 1
    assert "recursion" in " ".join(result["insights"]).lower()


def test_aggregate_multi_file():
    from core_analyzer import aggregate_multi_file_analysis

    results = [
        {"score": 80, "insights": ["test"]},
        {"score": 90, "insights": ["test2"]},
    ]
    agg = aggregate_multi_file_analysis(results)
    assert agg["avg_score"] == 85.0
    assert len(agg["insights"]) > 0


def test_ml_analogy():
    from analyzer import analyze_code

    result = analyze_code("print('test')")
    assert any("like:" in i for i in result["insights"])


if __name__ == "__main__":
    pytest.main(["-v"])
