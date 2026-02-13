from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.settings import ProductionSettings as ProductionSettingsModel
from app.schemas.settings import ProductionSettings, ProductionSettingsUpdate


router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/production", response_model=ProductionSettings)
def get_production_settings(db: Session = Depends(get_db)):
    """Получить настройки производства"""
    settings = db.query(ProductionSettingsModel).first()
    
    if not settings:
        # Создать настройки по умолчанию
        default_products = [
            {"name": "Курпа 2 размера", "bag_weight": 50, "target_percent": 61.0, "sale_price": 260, "constant_price": False},
            {"name": "Ем (корм)", "bag_weight": 40, "target_percent": 10.0, "sale_price": 110, "constant_price": True},
            {"name": "Сечка", "bag_weight": 50, "target_percent": 24.0, "sale_price": 80, "constant_price": False},
            {"name": "Сечка мука", "bag_weight": 40, "target_percent": 5.0, "sale_price": 300, "constant_price": False}
        ]
        
        settings = ProductionSettingsModel(
            products_config=default_products,
            overhead_stage1=13.0,
            overhead_stage2=8.0,
            expected_loss_percent=3.0
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    return settings


@router.patch("/production", response_model=ProductionSettings)
def update_production_settings(
    updates: ProductionSettingsUpdate,
    db: Session = Depends(get_db)
):
    """Обновить настройки производства"""
    settings = db.query(ProductionSettingsModel).first()
    
    if not settings:
        raise HTTPException(status_code=404, detail="Settings not found")
    
    # Обновляем только переданные поля
    update_data = updates.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(settings, field, value)
    
    db.commit()
    db.refresh(settings)
    
    return settings
