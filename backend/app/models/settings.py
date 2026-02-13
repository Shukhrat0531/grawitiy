from sqlalchemy import Column, Integer, String, Float, Boolean, JSON
from app.core.database import Base


class ProductionSettings(Base):
    __tablename__ = "production_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Настройки продукции (JSON для гибкости)
    # Формат: [{"name": "Курпа 2 размера", "bag_weight": 50, "target_percent": 61, "sale_price": 260, "constant_price": false}, ...]
    products_config = Column(JSON, nullable=False, default=[])
    
    # Производственные параметры
    overhead_stage1 = Column(Float, default=13.0)  # ₸/кг
    overhead_stage2 = Column(Float, default=8.0)   # ₸/кг
    expected_loss_percent = Column(Float, default=3.0)  # %
    
    # Для будущего расширения
    notes = Column(String, nullable=True)
