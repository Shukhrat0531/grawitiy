from sqlalchemy import Column, Integer, String, Float, Boolean
from ..core.database import Base

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    bag_weight_kg = Column(Float, nullable=True)  # Nullable для мусора
    sale_price = Column(Float, nullable=False)
    stage = Column(Integer, nullable=False, default=1)  # 1 или 2
    is_constant_price = Column(Boolean, default=False)  # Для черновика
