from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base

class Warehouse(Base):
    __tablename__ = "warehouses"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)  # "Склад 1", "Склад 2"
    description = Column(String, nullable=True)
    
    # Relationships
    stock_lots = relationship("StockLot", back_populates="warehouse")


class StockLot(Base):
    __tablename__ = "stock_lots"
    
    id = Column(Integer, primary_key=True, index=True)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity_kg = Column(Float, nullable=False)
    unit_cost = Column(Float, nullable=False)  # Себестоимость за кг
    source_type = Column(String, nullable=False)  # purchase / production_stage1 / production_stage2
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    warehouse = relationship("Warehouse", back_populates="stock_lots")
    product = relationship("Product")
