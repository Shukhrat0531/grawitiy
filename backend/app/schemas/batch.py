from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BatchBase(BaseModel):
    product_id: int
    quantity_kg: float
    purchase_price_per_kg: float

class BatchCreate(BatchBase):
    pass

class BatchClose(BaseModel):
    pass

class Batch(BatchBase):
    id: int
    remaining_kg: float  # Остаток партии
    status: str
    created_at: datetime
    closed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class BatchStatistics(BaseModel):
    batch_id: int
    initial_quantity_kg: float
    total_produced_kg: float
    loss_kg: float
    loss_percent: float
    products_breakdown: list
    # Financial metrics
    total_revenue: float
    total_cost: float
    profit: float
    profitability_percent: float
    profit_per_kg: float  # Прибыль с 1 кг сырья
