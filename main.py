import math
from collections import deque
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from asteval import Interpreter

from fastapi.responses import FileResponse
import os
from calculator import expand_percent

HISTORY_MAX = 1000
history = deque(maxlen=HISTORY_MAX)

app = FastAPI(title="Mini Calculator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Safe evaluator ----------
aeval = Interpreter(minimal=True, usersyms={"pi": math.pi, "e": math.e})
def preprocess(expr: str) -> str:
    """Preprocess the expression to replace 'x' with '*' and '÷' with '/'."""
    expr = expr.replace("×", "*").replace("÷", "/").replace("−", "-")
    # Handle cases like "2 x 2" or "2 % 2"
    expr = expr.replace(" ", "")
    return expr

# --- Paths to calculator-client ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIENT_DIR = os.path.join(BASE_DIR, "calculator-client")

# Serve index.html at "/"
@app.get("/")
async def serve_index():
    return FileResponse(os.path.join(CLIENT_DIR, "index.html"))

# Serve styles.css at "/styles.css"
@app.get("/styles.css")
async def serve_css():
    return FileResponse(os.path.join(CLIENT_DIR, "styles.css"))

# Serve index.js at "/index.js"
@app.get("/index.js")
async def serve_js():
    return FileResponse(os.path.join(CLIENT_DIR, "index.js"))

@app.post("/calculate")
def calculate(expr: str):
    try:
        code = expand_percent(expr)
        result = aeval(preprocess(code))
        if aeval.error:
            msg = "; ".join(str(e.get_error()) for e in aeval.error)
            aeval.error.clear()
            return {"ok": False, "expr": expr, "result": "", "error": msg}
        # TODO: Add history
        history.append({
            "timestamp": datetime.now().isoformat(),
            "expr": expr,
            "result": result
        })
        if history.maxlen == len(history):
            history.popleft()
        return {"ok": True, "expr": expr, "result": result, "error": ""}
    except Exception as e:
        return {"ok": False, "expr": expr, "error": str(e)}

# TODO GET /hisory

@app.get("/history")
def get_history(limit: int = 50):
    """Get the calculation history, limited by the 'limit' parameter."""
    if limit < 1 or limit > HISTORY_MAX:
        return {"ok": False, "error": f"Limit must be between 1 and {HISTORY_MAX}."}
    return list(history)[-limit:]

# TODO DELETE /history

@app.delete("/history")
def clear_history():
    """Clear the calculation history."""
    history.clear()
    return {"ok": True, "cleared": True}
