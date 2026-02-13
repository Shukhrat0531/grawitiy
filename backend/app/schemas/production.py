from pydantic import BaseModel
from typing import List, Optional
from datetime import date as date_type


class ProductionOutputCreate(BaseModel):
    product_id: int
    bags_count: int = 0
    remainder_kg: float = 0.0

class ProductionRunCreate(BaseModel):
    batch_id: Optional[int] = None
    date: date_type
    stage: int = 1
    input_product_id: Optional[int] = None
    outputs: List[ProductionOutputCreate]

class ProductionOutput(BaseModel):
    id: int
    product_id: int
    bags_count: int
    remainder_kg: float
    total_kg: float
    
    class Config:
        from_attributes = True

class ProductionRun(BaseModel):
    id: int
    batch_id: Optional[int]
    date: date_type
    stage: int
    overhead_per_kg: float
    outputs: List[ProductionOutput]
    
    class Config:
        from_attributes = True


class DailyReport(BaseModel):
    """Отчёт за день для директора"""
    date: date_type
    total_output_kg: float
    products: List[dict]  # {product_name, kg, percent} - общий список
    stage_1_products: List[dict]  # Продукты этапа 1
    stage_2_products: List[dict]  # Продукты этапа 2


class FinancialSummary(BaseModel):
    total_revenue: float
    total_cost: float
    total_profit: float
    avg_profitability: float
    total_output_kg: float
    total_input_kg: float
    total_loss_kg: float
    loss_percent: float
