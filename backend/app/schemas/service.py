from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional


class ServiceBase(BaseModel):
    date: date
    description: str
    quantity_kg: float
    price_per_kg: float
    cost_per_kg: float
    status: str = "completed"
    notes: Optional[str] = None


class ServiceCreate(ServiceBase):
    pass


class ServiceUpdate(BaseModel):
    date: Optional[date] = None
    description: Optional[str] = None
    quantity_kg: Optional[float] = None
    price_per_kg: Optional[float] = None
    cost_per_kg: Optional[float] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class Service(ServiceBase):
    id: int
    total_revenue: float
    total_cost: float
    profit: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class ServiceSummary(BaseModel):
    total_revenue: float
    total_cost: float
    total_profit: float
    count: int
