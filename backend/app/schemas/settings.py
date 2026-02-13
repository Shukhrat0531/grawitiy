from pydantic import BaseModel
from typing import List, Optional


class ProductConfig(BaseModel):
    name: str
    bag_weight: int
    target_percent: float
    sale_price: int
    constant_price: bool


class ProductionSettings(BaseModel):
    id: Optional[int] = None
    products_config: List[ProductConfig]
    overhead_stage1: float
    overhead_stage2: float
    expected_loss_percent: float
    notes: Optional[str] = None
    
    class Config:
        from_attributes = True


class ProductionSettingsUpdate(BaseModel):
    products_config: Optional[List[ProductConfig]] = None
    overhead_stage1: Optional[float] = None
    overhead_stage2: Optional[float] = None
    expected_loss_percent: Optional[float] = None
    notes: Optional[str] = None
