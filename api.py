from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any, Optional
from analyzer import get_ai_suggestions, analyze_code, get_code_suggestion
import os

app = FastAPI(title="Pro Code Reviewer API", version="2.0")

class CodeRequest(BaseModel):
    code: str
    security: bool = True
    style: bool = True
    complexity: bool = True

class ResultsRequest(BaseModel):
    results: Dict[str, Any]
    security: bool = True
    style: bool = True
    complexity: bool = True

class CodeSuggestRequest(BaseModel):
    prompt: str

@app.get("/")
async def root():
    return {"message": "Pro Code Reviewer API - POST to /analyze, /suggestions or /code-suggest"}

@app.post("/analyze")
async def analyze_endpoint(request: CodeRequest):
    """Analyze code, return structured results."""
    try:
        results = analyze_code(request.code)
        return {"status": "success", "data": results}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/suggestions")
async def suggestions_endpoint(request: ResultsRequest):
    """Get AI suggestions from results."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {"status": "error", "message": "OPENAI_API_KEY not set"}
    
    try:
        suggestions = get_ai_suggestions(
            request.results, 
            request.security, 
            request.style, 
            request.complexity
        )
        return {"status": "success", "data": suggestions}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/code-suggest")
async def code_suggest_endpoint(request: CodeSuggestRequest):
    """Generate code from prompt using Groq."""
    try:
        code = get_code_suggestion(request.prompt)
        return {"status": "success", "data": code}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

