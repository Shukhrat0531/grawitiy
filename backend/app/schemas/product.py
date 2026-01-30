from pydantic import BaseModel
from typing import Optional

class ProductBase(BaseModel):
    name: str
    bag_weight_kg: Optional[float] = None
    sale_price: float
    stage: int = 1
    is_constant_price: bool = False

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    bag_weight_kg: Optional[float] = None
    sale_price: Optional[float] = None
    stage: Optional[int] = None
    is_constant_price: Optional[bool] = None

class Product(ProductBase):
    id: int
    
    class Config:
        from_attributes = True
