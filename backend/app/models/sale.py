from sqlalchemy import Column, Integer, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from datetime import date
from ..core.database import Base

class Sale(Base):
    __tablename__ = "sales"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, default=date.today)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    bags_count = Column(Integer, default=0)
    remainder_kg = Column(Float, default=0.0)
    total_kg = Column(Float, nullable=False)
    sale_price_per_kg = Column(Float, nullable=False)
    revenue = Column(Float, nullable=False)
    cost = Column(Float, nullable=False)  # FIFO себестоимость
    margin = Column(Float, nullable=False)  # revenue - cost
    
    # Relationships
    product = relationship("Product")
