from fastapi import APIRouter, Depends
from asteval import Interpreter
import math
from datetime import datetime, timedelta
from sqlmodel import select, col
from app.models import Expression, CalculatorLog, Session as AppSession
from app.dependencies import get_history, expand_percent, HISTORY_MAX
from app.database import get_session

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
    history = Depends(get_history),
    session = Depends(get_session)
    ):
    try:
        #code = expand_percent(expr)
        code = expand_percent(expr.expr)
        result = aeval(preprocess(code))
        if aeval.error:
            msg = "; ".join(str(e.get_error()) for e in aeval.error)
            aeval.error.clear()
            return {"ok": False, "expr": expr, "result": "", "error": msg}

        now = datetime.now()
        now_iso = datetime.now().isoformat()

        # 1) Get latest CalculatorLog (newest first)
        latest_log = session.exec(
            select(CalculatorLog).order_by(col(CalculatorLog.id).desc()).limit(1)
        ).first()

        # 2) Compare timestamp to current
        gap_exceeded = False
        if latest_log and latest_log.timestamp:
            try:
                last_ts = datetime.fromisoformat(latest_log.timestamp)
                gap_exceeded = (now - last_ts) > timedelta(seconds=10)
            except Exception:
                # Fallback: if parsing fails, treat as gap exceeded to start a fresh session
                gap_exceeded = True
        else:
            # No previous log means start a new session
            gap_exceeded = True

        # 3) If >10s since last call, close old session and create a new one
        if gap_exceeded:
            # Update old session. We consider the latest session by started_at.
            last_session = session.exec(
                select(AppSession).order_by(col(AppSession.started_at).desc()).limit(1)
            ).first()
            if last_session and not getattr(last_session, "ended_at", None):
                last_session.ended_at = now_iso
                session.add(last_session)

            # Create a new session
            new_session = AppSession(name=f"session-{now.strftime('%Y%m%d%H%M%S')}", started_at=now_iso)
            session.add(new_session)
            session.commit()
            session.refresh(new_session)

        log = CalculatorLog(
            session_id=new_session.id if gap_exceeded else (latest_log.session_id if latest_log else None),
            timestamp=now_iso,
            expr=expr.expr,
            result=str(result)
        )
        session.add(log)
        session.commit()
        session.refresh(log)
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
    

    