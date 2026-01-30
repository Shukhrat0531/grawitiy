from sqlalchemy import Column, Integer, String, Float, Date
from datetime import date
from ..core.database import Base

class Expense(Base):
    __tablename__ = "expenses"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, default=date.today)
    category = Column(String, nullable=False)  # Электричество, зарплата, ремонт и т.д.
    amount = Column(Float, nullable=False)
    description = Column(String, nullable=True)
