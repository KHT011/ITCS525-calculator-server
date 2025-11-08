from fastapi import APIRouter, Depends
from sqlmodel import select, col
from sqlalchemy import delete
from app.dependencies import get_history, HISTORY_MAX
from app.database import get_session
from app.models import CalculatorLog, Session

router = APIRouter(prefix="/history", tags=["history"])

@router.get("/")
def return_history(limit: int = 50, session = Depends(get_session)) -> list[CalculatorLog]:
    # Cap limit to configured max
    capped = max(0, min(limit, HISTORY_MAX))
    
    rows = session.exec(
        select(CalculatorLog).order_by(col(CalculatorLog.id).desc()).limit(capped)
    ).all()
    return rows

@router.delete("/")
def clear_history(history = Depends(get_history), session = Depends(get_session)):
    sessions_to_delete = session.exec(select(Session)).all()
    for s in sessions_to_delete:
        session.delete(s)
    session.commit()
    history.clear()
    return {"ok": True, "cleared": True}