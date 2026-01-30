from sqlalchemy import Column, Integer, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from datetime import date
from ..core.database import Base

class ProductionRun(Base):
    __tablename__ = "production_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=True)
    date = Column(Date, default=date.today)
    stage = Column(Integer, nullable=False, default=1)  # 1 или 2
    input_product_id = Column(Integer, ForeignKey("products.id"), nullable=True)  # Для stage 2
    overhead_per_kg = Column(Float, nullable=False)  # 13 для stage 1, 8 для stage 2
    
    # Relationships
    batch = relationship("Batch", back_populates="production_runs")
    input_product = relationship("Product", foreign_keys=[input_product_id])
    outputs = relationship("ProductionOutput", back_populates="production_run")


class ProductionOutput(Base):
    __tablename__ = "production_outputs"
    
    id = Column(Integer, primary_key=True, index=True)
    production_run_id = Column(Integer, ForeignKey("production_runs.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    bags_count = Column(Integer, default=0)
    remainder_kg = Column(Float, default=0.0)
    total_kg = Column(Float, nullable=False)  # Рассчитывается: bags * bag_weight + remainder
    
    # Relationships
    production_run = relationship("ProductionRun", back_populates="outputs")
    product = relationship("Product")
