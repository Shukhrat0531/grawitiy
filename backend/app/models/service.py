from sqlalchemy import Column, Integer, String, Float, Date, DateTime
from datetime import datetime
from app.core.database import Base


class Service(Base):
    __tablename__ = "services"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    description = Column(String, nullable=False)  # "Переработка курпы для клиента X"
    quantity_kg = Column(Float, nullable=False)  # 10000
    price_per_kg = Column(Float, nullable=False)  # 30
    cost_per_kg = Column(Float, nullable=False)  # 13 (себестоимость)
    status = Column(String, default="completed")  # completed, in_progress
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Расчетные поля реализуются через property или в схеме:
    # total_revenue = quantity_kg * price_per_kg
    # total_cost = quantity_kg * cost_per_kg
    # profit = total_revenue - total_cost
