from fastapi import APIRouter, Depends
from asteval import Interpreter
import math
from datetime import datetime
from app.schemas import Expression, CalculatorLog
from app.dependencies import get_history, expand_percent, HISTORY_MAX

router = APIRouter(prefix="/calculate", tags=["calculator"])

# ---------- Safe evaluator ----------
aeval = Interpreter(minimal=True, usersyms={"pi": math.pi, "e": math.e})
def preprocess(expr: str) -> str:
    """Preprocess the expression to replace 'x' with '*' and '÷' with '/'."""
    expr = expr.replace("×", "*").replace("÷", "/").replace("−", "-").replace("x", "*")
    # Handle cases like "2 x 2" or "2 % 2"
    expr = expr.replace(" ", "")
    return expr

@router.post("/")
def calculate(
    expr: Expression,
    history = Depends(get_history)
    ):
    try:
        #code = expand_percent(expr)
        code = expand_percent(expr.expr)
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
    

    