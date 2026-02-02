from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base

class Batch(Base):
    __tablename__ = "batches"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity_kg = Column(Float, nullable=False)  # Исходное количество
    remaining_kg = Column(Float, nullable=False)  # Остаток партии
    purchase_price_per_kg = Column(Float, nullable=False)
    status = Column(String, default="active")  # active / closed
    created_at = Column(DateTime, default=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)
    
    # Financial metrics (calculated when closing batch)
    total_revenue = Column(Float, nullable=True)
    total_cost = Column(Float, nullable=True)
    profit = Column(Float, nullable=True)
    profitability_percent = Column(Float, nullable=True)
    
    # Relationships
    product = relationship("Product")
    production_runs = relationship("ProductionRun", back_populates="batch")
