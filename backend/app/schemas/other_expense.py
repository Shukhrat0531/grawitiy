from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional


class OtherExpenseBase(BaseModel):
    date: date
    description: str
    amount: float
    category: Optional[str] = None
    notes: Optional[str] = None


class OtherExpenseCreate(OtherExpenseBase):
    pass


class OtherExpenseUpdate(BaseModel):
    date: Optional[date] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    category: Optional[str] = None
    notes: Optional[str] = None


class OtherExpense(OtherExpenseBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class OtherExpenseSummary(BaseModel):
    total_amount: float
    count: int
