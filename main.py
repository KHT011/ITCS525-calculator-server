import math
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from asteval import Interpreter

from fastapi.responses import FileResponse
import os
#from calculator import expand_percent
from models import Expression, CalculatorLog

HISTORY_MAX = 1000
history : list[CalculatorLog] = []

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
    expr = expr.replace("×", "*").replace("÷", "/").replace("−", "-").replace("x", "*")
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
def calculate(expr: Expression):
    try:
        #code = expand_percent(expr)
        code = expr.expand_percent()
        result = aeval(preprocess(code))
        if aeval.error:
            msg = "; ".join(str(e.get_error()) for e in aeval.error)
            aeval.error.clear()
            return {"ok": False, "expr": expr, "result": "", "error": msg}
        # TODO: Add history
        log = CalculatorLog(
            timestamp=datetime.now().isoformat(),
            expr=expr.expr,
            result=str(result)
        )
        history.append(log)
        # history.append({
        #     "timestamp": datetime.now().isoformat(),
        #     "expr": expr,
        #     "result": result
        # })
        if len(history) > HISTORY_MAX:
            history.pop(0)
        return {"ok": True, "expr": expr, "result": result, "error": ""}
    except Exception as e:
        return {"ok": False, "expr": expr, "error": str(e)}

# TODO GET /hisory

@app.get("/history", response_model=list[CalculatorLog])
def get_history(limit: int = 50):
    """Get the calculation history, limited by the 'limit' parameter."""
    if limit < 1 or limit > HISTORY_MAX:
        return []
    return history[-limit:]

# TODO DELETE /history

@app.delete("/history")
def clear_history():
    """Clear the calculation history."""
    history.clear()
    return {"ok": True, "cleared": True}
