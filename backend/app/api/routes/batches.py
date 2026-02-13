from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from datetime import datetime
from app.core.database import get_db
from app.models.batch import Batch as BatchModel
from app.models.production import ProductionRun, ProductionOutput
from app.schemas.batch import Batch, BatchCreate, BatchClose, BatchStatistics


router = APIRouter(prefix="/batches", tags=["batches"])

@router.get("/", response_model=List[Batch])
def get_batches(db: Session = Depends(get_db)):
    """Получить все партии"""
    return db.query(BatchModel).all()

@router.get("/active", response_model=Batch)
def get_active_batch(db: Session = Depends(get_db)):
    """Получить активную партию"""
    batch = db.query(BatchModel).filter(BatchModel.status == "active").first()
    if not batch:
        raise HTTPException(status_code=404, detail="No active batch found")
    return batch

@router.post("/", response_model=Batch)
def create_batch(batch: BatchCreate, db: Session = Depends(get_db)):
    """Создать новую партию сырья"""
    # Можно создавать несколько активных партий одновременно
    batch_dict = batch.dict()
    batch_dict['remaining_kg'] = batch_dict['quantity_kg']  # Изначально остаток = всё количество
    db_batch = BatchModel(**batch_dict)
    db.add(db_batch)
    db.commit()
    db.refresh(db_batch)
    return db_batch

@router.post("/{batch_id}/close", response_model=BatchStatistics)
def close_batch(batch_id: int, db: Session = Depends(get_db)):
    """Закрыть партию и рассчитать потери и финансовые показатели"""
    batch = db.query(BatchModel).filter(BatchModel.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    if batch.status != "active":
        raise HTTPException(status_code=400, detail="Batch is already closed")
    
    # Получаем все производственные отчёты этой партии (только stage 1)
    production_runs = db.query(ProductionRun).filter(
        ProductionRun.batch_id == batch_id,
        ProductionRun.stage == 1
    ).all()
    
    # Суммируем всю выпущенную продукцию
    total_produced = 0
    products_breakdown = {}
    total_overhead = 0  # Накладные расходы
    
    for run in production_runs:
        # Рассчитываем накладные для этого прогона
        run_output_kg = sum(output.total_kg for output in run.outputs)
        total_overhead += run_output_kg * run.overhead_per_kg
        
        for output in run.outputs:
            total_produced += output.total_kg
            if output.product_id not in products_breakdown:
                products_breakdown[output.product_id] = {
                    "product_id": output.product_id,
                    "product_name": output.product.name,
                    "total_kg": 0,
                    "sale_price": output.product.sale_price
                }
            products_breakdown[output.product_id]["total_kg"] += output.total_kg
    
    # Считаем потери
    loss_kg = batch.quantity_kg - total_produced
    loss_percent = (loss_kg / batch.quantity_kg * 100) if batch.quantity_kg > 0 else 0
    
    # Рассчитываем финансовые показатели
    total_revenue = sum(output.product.sale_price * output.total_kg for run in production_runs for output in run.outputs)
    total_cost = batch.quantity_kg * batch.purchase_price_per_kg + sum(run.overhead_per_kg * sum(output.total_kg for output in run.outputs) for run in production_runs)
    profit = total_revenue - total_cost
    profitability_percent = (profit / total_cost * 100) if total_cost > 0 else 0
    
    # Рассчитываем проценты по продуктам ОТ ИСХОДНОГО КОЛИЧЕСТВА
    products_list = []
    for product_data in products_breakdown.values():
        product_data["percent"] = (product_data["total_kg"] / batch.quantity_kg * 100) if batch.quantity_kg > 0 else 0
        products_list.append(product_data)
    
    # Добавляем потери как отдельный элемент
    if loss_kg > 0:
        products_list.append({
            "product_name": "Потери",
            "total_kg": loss_kg,
            "percent": loss_percent
        })
    
    # Закрываем партию и сохраняем финансовые показатели
    batch.status = "closed"
    batch.closed_at = datetime.utcnow()
    batch.total_revenue = total_revenue
    batch.total_cost = total_cost
    batch.profit = profit
    batch.profitability_percent = profitability_percent
    db.commit()
    
    return BatchStatistics(
        batch_id=batch.id,
        initial_quantity_kg=batch.quantity_kg,
        total_produced_kg=total_produced,
        loss_kg=loss_kg,
        loss_percent=loss_percent,
        products_breakdown=products_list,
        total_revenue=total_revenue,
        total_cost=total_cost,
        profit=profit,
        profitability_percent=profitability_percent,
        profit_per_kg=profit / batch.quantity_kg if batch.quantity_kg > 0 else 0
    )

@router.get("/{batch_id}/statistics", response_model=BatchStatistics)
def get_batch_statistics(batch_id: int, db: Session = Depends(get_db)):
    """Получить статистику по партии"""
    batch = db.query(BatchModel).filter(BatchModel.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    # Получаем все производственные отчёты этой партии (только stage 1)
    production_runs = db.query(ProductionRun).filter(
        ProductionRun.batch_id == batch_id,
        ProductionRun.stage == 1
    ).all()
    
    # Суммируем всю выпущенную продукцию
    total_produced = 0
    products_breakdown = {}
    total_overhead = 0
    
    for run in production_runs:
        # Рассчитываем накладные для этого прогона
        run_output_kg = sum(output.total_kg for output in run.outputs)
        total_overhead += run_output_kg * run.overhead_per_kg
        
        for output in run.outputs:
            total_produced += output.total_kg
            if output.product_id not in products_breakdown:
                products_breakdown[output.product_id] = {
                    "product_id": output.product_id,
                    "product_name": output.product.name,
                    "total_kg": 0,
                    "sale_price": output.product.sale_price
                }
            products_breakdown[output.product_id]["total_kg"] += output.total_kg
    
    # Рассчитываем потери
    loss_kg = batch.quantity_kg - total_produced
    loss_percent = (loss_kg / batch.quantity_kg * 100) if batch.quantity_kg > 0 else 0
    
    # Рассчитываем финансовые показатели
    # Всегда рассчитываем заново для обеспечения актуальности данных
    total_revenue = sum(
        product_data["total_kg"] * product_data["sale_price"] 
        for product_data in products_breakdown.values()
    )
    purchase_cost = batch.quantity_kg * batch.purchase_price_per_kg
    total_cost = purchase_cost + total_overhead
    profit = total_revenue - total_cost
    profitability_percent = (profit / total_cost * 100) if total_cost > 0 else 0
    
    # Рассчитываем проценты по продуктам ОТ ИСХОДНОГО КОЛИЧЕСТВА
    products_list = []
    for product_data in products_breakdown.values():
        product_data["percent"] = (product_data["total_kg"] / batch.quantity_kg * 100) if batch.quantity_kg > 0 else 0
        products_list.append(product_data)
    
    # Добавляем потери как отдельный элемент
    if loss_kg > 0:
        products_list.append({
            "product_name": "Потери",
            "total_kg": loss_kg,
            "percent": loss_percent
        })
    
    return BatchStatistics(
        batch_id=batch.id,
        initial_quantity_kg=batch.quantity_kg,
        total_produced_kg=total_produced,
        loss_kg=loss_kg,
        loss_percent=loss_percent,
        products_breakdown=products_list,
        total_revenue=total_revenue,
        total_cost=total_cost,
        profit=profit,
        profitability_percent=profitability_percent,
        profit_per_kg=profit / batch.quantity_kg if batch.quantity_kg > 0 else 0
    )
