from sqlalchemy import Column, Integer, String, Float, Date, DateTime
from datetime import datetime
from app.core.database import Base


class OtherExpense(Base):
    __tablename__ = "other_expenses"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    description = Column(String, nullable=False)  # "Ремонт оборудования"
    amount = Column(Float, nullable=False)
    category = Column(String, nullable=True)  # "Maintenance", "Utilities", "Transport"
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
