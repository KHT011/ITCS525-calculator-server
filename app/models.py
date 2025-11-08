from typing import Optional
from sqlmodel import SQLModel, Field, Column, Integer, Relationship
from sqlalchemy import ForeignKey

class Session(SQLModel, table=True):
    id : Optional[int] = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, autoincrement=True, index=True),
    )
    name: str
    started_at: str
    ended_at: Optional[str] = None
    logs: list["CalculatorLog"] = Relationship(back_populates="session", cascade_delete=True)

class Expression(SQLModel):
    expr: str

class CalculatorLog(SQLModel, table=True):
    id: Optional[int] = Field(
        default=None,
        sa_column=Column(Integer, primary_key=True, autoincrement=True, index=True),
    )
    expr: str
    timestamp: str
    result: str
    # Foreign key to Session
    session_id: Optional[int] = Field(
        default=None,
        sa_column=Column(Integer, ForeignKey("session.id"), index=True, nullable=True),
    )
    # ORM relationship back to Session
    session: Optional["Session"] = Relationship(back_populates="logs")
