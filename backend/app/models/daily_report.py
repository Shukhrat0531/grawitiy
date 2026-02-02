from sqlalchemy import Column, Integer, Float, Date, DateTime, JSON
from datetime import datetime
from ..core.database import Base

class DailyProductionReport(Base):
    __tablename__ = "daily_production_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, unique=True, index=True)
    total_output_kg = Column(Float, default=0)
    stage_1_total_kg = Column(Float, default=0)
    stage_2_total_kg = Column(Float, default=0)
    products_data = Column(JSON)  # Сохраняем полный отчёт
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
