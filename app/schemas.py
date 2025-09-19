from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BaseExpression(BaseModel):
    expr: str

class ExpressionIn(BaseExpression):
    pass

class ExpressionOut(BaseExpression):
    timestamp: str
    result: str


# For backwards compatibility
Expression = ExpressionIn
CalculatorLog = ExpressionOut