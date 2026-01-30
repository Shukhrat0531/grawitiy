from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from datetime import date
from app.core.database import get_db
from app.models.production import ProductionRun as ProductionRunModel, ProductionOutput as ProductionOutputModel
from app.models.product import Product as ProductModel
from app.models.warehouse import StockLot, Warehouse
from app.schemas.production import ProductionRun, ProductionRunCreate, DailyReport


router = APIRouter(prefix="/production", tags=["production"])

@router.post("/", response_model=ProductionRun)
def create_production_run(production: ProductionRunCreate, db: Session = Depends(get_db)):
    """Создать производственный отчёт (рабочие вводят мешки)"""
    
    # Определяем overhead
    overhead_per_kg = 13.0 if production.stage == 1 else 8.0
    
    # Создаём production run
    db_run = ProductionRunModel(
        batch_id=production.batch_id,
        date=production.date,
        stage=production.stage,
        input_product_id=production.input_product_id,
        overhead_per_kg=overhead_per_kg
    )
    db.add(db_run)
    db.flush()
    
    # Создаём outputs и рассчитываем total_kg
    total_input_kg = 0
    
    for output in production.outputs:
        product = db.query(ProductModel).filter(ProductModel.id == output.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {output.product_id} not found")
        
        # Рассчитываем total_kg: мешки * вес_мешка + остаток
        total_kg = (output.bags_count * (product.bag_weight_kg or 0)) + output.remainder_kg
        total_input_kg += total_kg
        
        db_output = ProductionOutputModel(
            production_run_id=db_run.id,
            product_id=output.product_id,
            bags_count=output.bags_count,
            remainder_kg=output.remainder_kg,
            total_kg=total_kg
        )
        db.add(db_output)
        
        # Добавляем на склад 2
        warehouse_2 = db.query(Warehouse).filter(Warehouse.name == "Склад 2").first()
        if not warehouse_2:
            # Создаём склад 2, если его нет
            warehouse_2 = Warehouse(name="Склад 2", description="Готовая продукция")
            db.add(warehouse_2)
            db.flush()
        
        # Рассчитываем себестоимость
        if production.stage == 1:
            # Для стадии 1: цена закупа + overhead
            from ...models.batch import Batch
            batch = db.query(Batch).filter(Batch.id == production.batch_id).first()
            if batch:
                unit_cost = batch.purchase_price_per_kg + overhead_per_kg
            else:
                unit_cost = overhead_per_kg
            source_type = "production_stage1"
        else:
            # Для стадии 2: берём себестоимость входного продукта + overhead
            # Упрощённо: берём среднюю себестоимость входного продукта
            avg_cost = db.query(func.avg(StockLot.unit_cost)).filter(
                StockLot.product_id == production.input_product_id,
                StockLot.warehouse_id == warehouse_2.id
            ).scalar() or 0
            unit_cost = avg_cost + overhead_per_kg
            source_type = "production_stage2"
        
        # Создаём stock lot
        stock_lot = StockLot(
            warehouse_id=warehouse_2.id,
            product_id=output.product_id,
            quantity_kg=total_kg,
            unit_cost=unit_cost,
            source_type=source_type
        )
        db.add(stock_lot)
    
    # Если stage 2, списываем входной продукт со склада 2
    if production.stage == 2 and production.input_product_id:
        # FIFO списание
        stock_lots = db.query(StockLot).filter(
            StockLot.product_id == production.input_product_id,
            StockLot.warehouse_id == warehouse_2.id,
            StockLot.quantity_kg > 0
        ).order_by(StockLot.created_at).all()
        
        remaining_to_deduct = total_input_kg
        for lot in stock_lots:
            if remaining_to_deduct <= 0:
                break
            
            if lot.quantity_kg >= remaining_to_deduct:
                lot.quantity_kg -= remaining_to_deduct
                remaining_to_deduct = 0
            else:
                remaining_to_deduct -= lot.quantity_kg
                lot.quantity_kg = 0
    
    db.commit()
    db.refresh(db_run)
    return db_run


@router.get("/daily/{report_date}", response_model=DailyReport)
def get_daily_report(report_date: date, db: Session = Depends(get_db)):
    """Получить дневной отчёт для директора с разбивкой по этапам"""
    
    # Собираем данные для этапа 1
    runs_stage_1 = db.query(ProductionRunModel).filter(
        ProductionRunModel.date == report_date,
        ProductionRunModel.stage == 1
    ).all()
    
    # Собираем данные для этапа 2
    runs_stage_2 = db.query(ProductionRunModel).filter(
        ProductionRunModel.date == report_date,
        ProductionRunModel.stage == 2
    ).all()
    
    total_output_kg = 0
    products_dict = {}
    stage_1_dict = {}
    stage_2_dict = {}
    
    # Обрабатываем этап 1
    total_stage_1 = 0
    for run in runs_stage_1:
        for output in run.outputs:
            total_output_kg += output.total_kg
            total_stage_1 += output.total_kg
            
            # Общий словарь
            if output.product_id not in products_dict:
                products_dict[output.product_id] = {
                    "product_name": output.product.name,
                    "kg": 0
                }
            products_dict[output.product_id]["kg"] += output.total_kg
            
            # Словарь для этапа 1
            if output.product_id not in stage_1_dict:
                stage_1_dict[output.product_id] = {
                    "product_name": output.product.name,
                    "kg": 0
                }
            stage_1_dict[output.product_id]["kg"] += output.total_kg
    
    # Обрабатываем этап 2
    total_stage_2 = 0
    for run in runs_stage_2:
        for output in run.outputs:
            total_output_kg += output.total_kg
            total_stage_2 += output.total_kg
            
            # Общий словарь
            if output.product_id not in products_dict:
                products_dict[output.product_id] = {
                    "product_name": output.product.name,
                    "kg": 0
                }
            products_dict[output.product_id]["kg"] += output.total_kg
            
            # Словарь для этапа 2
            if output.product_id not in stage_2_dict:
                stage_2_dict[output.product_id] = {
                    "product_name": output.product.name,
                    "kg": 0
                }
            stage_2_dict[output.product_id]["kg"] += output.total_kg
    
    # Рассчитываем проценты для общего списка
    products_list = []
    for product_data in products_dict.values():
        product_data["percent"] = (product_data["kg"] / total_output_kg * 100) if total_output_kg > 0 else 0
        products_list.append(product_data)
    
    # Рассчитываем проценты для этапа 1
    stage_1_list = []
    for product_data in stage_1_dict.values():
        product_data["percent"] = (product_data["kg"] / total_stage_1 * 100) if total_stage_1 > 0 else 0
        stage_1_list.append(product_data)
    
    # Рассчитываем проценты для этапа 2
    stage_2_list = []
    for product_data in stage_2_dict.values():
        product_data["percent"] = (product_data["kg"] / total_stage_2 * 100) if total_stage_2 > 0 else 0
        stage_2_list.append(product_data)
    
    return DailyReport(
        date=report_date,
        total_output_kg=total_output_kg,
        products=products_list,
        stage_1_products=stage_1_list,
        stage_2_products=stage_2_list
    )

