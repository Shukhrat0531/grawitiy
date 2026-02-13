from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime
from typing import List, Optional
from app.core.database import get_db
from app.models.service import Service as ServiceModel
from app.schemas.service import Service, ServiceCreate, ServiceUpdate, ServiceSummary


router = APIRouter(prefix="/services", tags=["services"])


@router.get("/", response_model=List[Service])
def get_services(
    skip: int = 0,
    limit: int = 100,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """Получить список всех услуг"""
    query = db.query(ServiceModel)
    
    if start_date:
        query = query.filter(ServiceModel.date >= start_date)
    if end_date:
        query = query.filter(ServiceModel.date <= end_date)
    
    services = query.order_by(ServiceModel.date.desc()).offset(skip).limit(limit).all()
    
    # Добавляем расчетные поля
    result = []
    for service in services:
        service_dict = {
            "id": service.id,
            "date": service.date,
            "description": service.description,
            "quantity_kg": service.quantity_kg,
            "price_per_kg": service.price_per_kg,
            "cost_per_kg": service.cost_per_kg,
            "status": service.status,
            "notes": service.notes,
            "created_at": service.created_at,
            "total_revenue": service.quantity_kg * service.price_per_kg,
            "total_cost": service.quantity_kg * service.cost_per_kg,
            "profit": (service.quantity_kg * service.price_per_kg) - (service.quantity_kg * service.cost_per_kg)
        }
        result.append(Service(**service_dict))
    
    return result


@router.get("/summary", response_model=ServiceSummary)
def get_services_summary(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """Получить сводку по услугам за период"""
    query = db.query(ServiceModel)
    
    if start_date:
        query = query.filter(ServiceModel.date >= start_date)
    if end_date:
        query = query.filter(ServiceModel.date <= end_date)
    
    services = query.all()
    
    total_revenue = sum(s.quantity_kg * s.price_per_kg for s in services)
    total_cost = sum(s.quantity_kg * s.cost_per_kg for s in services)
    total_profit = total_revenue - total_cost
    
    return ServiceSummary(
        total_revenue=total_revenue,
        total_cost=total_cost,
        total_profit=total_profit,
        count=len(services)
    )


@router.get("/{service_id}", response_model=Service)
def get_service(service_id: int, db: Session = Depends(get_db)):
    """Получить детали услуги"""
    service = db.query(ServiceModel).filter(ServiceModel.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    service_dict = {
        "id": service.id,
        "date": service.date,
        "description": service.description,
        "quantity_kg": service.quantity_kg,
        "price_per_kg": service.price_per_kg,
        "cost_per_kg": service.cost_per_kg,
        "status": service.status,
        "notes": service.notes,
        "created_at": service.created_at,
        "total_revenue": service.quantity_kg * service.price_per_kg,
        "total_cost": service.quantity_kg * service.cost_per_kg,
        "profit": (service.quantity_kg * service.price_per_kg) - (service.quantity_kg * service.cost_per_kg)
    }
    
    return Service(**service_dict)


@router.post("/", response_model=Service, status_code=201)
def create_service(service: ServiceCreate, db: Session = Depends(get_db)):
    """Создать новую услугу"""
    db_service = ServiceModel(**service.dict())
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    
    service_dict = {
        "id": db_service.id,
        "date": db_service.date,
        "description": db_service.description,
        "quantity_kg": db_service.quantity_kg,
        "price_per_kg": db_service.price_per_kg,
        "cost_per_kg": db_service.cost_per_kg,
        "status": db_service.status,
        "notes": db_service.notes,
        "created_at": db_service.created_at,
        "total_revenue": db_service.quantity_kg * db_service.price_per_kg,
        "total_cost": db_service.quantity_kg * db_service.cost_per_kg,
        "profit": (db_service.quantity_kg * db_service.price_per_kg) - (db_service.quantity_kg * db_service.cost_per_kg)
    }
    
    return Service(**service_dict)


@router.patch("/{service_id}", response_model=Service)
def update_service(service_id: int, service_update: ServiceUpdate, db: Session = Depends(get_db)):
    """Обновить услугу"""
    service = db.query(ServiceModel).filter(ServiceModel.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    update_data = service_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(service, field, value)
    
    db.commit()
    db.refresh(service)
    
    service_dict = {
        "id": service.id,
        "date": service.date,
        "description": service.description,
        "quantity_kg": service.quantity_kg,
        "price_per_kg": service.price_per_kg,
        "cost_per_kg": service.cost_per_kg,
        "status": service.status,
        "notes": service.notes,
        "created_at": service.created_at,
        "total_revenue": service.quantity_kg * service.price_per_kg,
        "total_cost": service.quantity_kg * service.cost_per_kg,
        "profit": (service.quantity_kg * service.price_per_kg) - (service.quantity_kg * service.cost_per_kg)
    }
    
    return Service(**service_dict)


@router.delete("/{service_id}", status_code=204)
def delete_service(service_id: int, db: Session = Depends(get_db)):
    """Удалить услугу"""
    service = db.query(ServiceModel).filter(ServiceModel.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    db.delete(service)
    db.commit()
    
    return None
