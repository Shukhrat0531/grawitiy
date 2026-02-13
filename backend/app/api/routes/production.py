from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from datetime import date
from app.core.database import get_db
from app.models.production import ProductionRun as ProductionRunModel, ProductionOutput as ProductionOutputModel
from app.models.product import Product as ProductModel
from app.models.warehouse import StockLot, Warehouse
from app.schemas.production import ProductionRun, ProductionRunCreate, DailyReport, FinancialSummary


router = APIRouter(prefix="/production", tags=["production"])

@router.post("/", response_model=ProductionRun)
def create_production_run(production: ProductionRunCreate, db: Session = Depends(get_db)):
    """Создать производственный отчёт (рабочие вводят мешки)"""
    
    # Определяем overhead
    overhead_per_kg = 13.0 if production.stage == 1 else 8.0
    
    # Валидация для этапа 2: проверяем наличие входного продукта
    if production.stage == 2:
        if not production.input_product_id:
            raise HTTPException(
                status_code=400, 
                detail="Для этапа 2 необходимо указать входной продукт из этапа 1"
            )
        
        # Проверяем, что входной продукт существует и относится к этапу 1
        input_product = db.query(ProductModel).filter(ProductModel.id == production.input_product_id).first()
        if not input_product:
            raise HTTPException(status_code=404, detail="Входной продукт не найден")
        
        if input_product.stage != 1:
            raise HTTPException(
                status_code=400, 
                detail="Входной продукт должен быть продуктом этапа 1"
            )
        
        # Проверяем наличие продукта на складе
        warehouse_2 = db.query(Warehouse).filter(Warehouse.name == "Склад 2").first()
        if not warehouse_2:
            raise HTTPException(
                status_code=400, 
                detail="Нет продукции этапа 1 на складе. Сначала создайте производство этапа 1."
            )
        
        # Проверяем количество на складе
        available_qty = db.query(func.sum(StockLot.quantity_kg)).filter(
            StockLot.product_id == production.input_product_id,
            StockLot.warehouse_id == warehouse_2.id,
            StockLot.quantity_kg > 0
        ).scalar() or 0
        
        if available_qty <= 0:
            raise HTTPException(
                status_code=400, 
                detail=f"Продукт '{input_product.name}' отсутствует на складе. Сначала произведите его на этапе 1."
            )
    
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
        warehouse_2 = db.query(Warehouse).filter(Warehouse.name == "Склад 2").first()
        
        # Проверяем достаточно ли продукта для производства
        available_qty = db.query(func.sum(StockLot.quantity_kg)).filter(
            StockLot.product_id == production.input_product_id,
            StockLot.warehouse_id == warehouse_2.id,
            StockLot.quantity_kg > 0
        ).scalar() or 0
        
        if available_qty < total_input_kg:
            input_product = db.query(ProductModel).filter(ProductModel.id == production.input_product_id).first()
            raise HTTPException(
                status_code=400,
                detail=f"Недостаточно '{input_product.name}' на складе. Доступно: {available_qty} кг, требуется: {total_input_kg} кг"
            )
        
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
    
    # Если stage 1, вычитаем из партии
    if production.stage == 1:
        from app.models.batch import Batch
        batch = db.query(Batch).filter(Batch.id == production.batch_id).first()
        if not batch:
            raise HTTPException(status_code=404, detail="Batch not found")
        
        if batch.remaining_kg < total_input_kg:
            raise HTTPException(
                status_code=400, 
                detail=f"Недостаточно сырья в партии. Остаток: {batch.remaining_kg} кг, требуется: {total_input_kg} кг"
            )
        
        batch.remaining_kg -= total_input_kg
    
    db.commit()
    db.refresh(db_run)
    
    # Обновляем дневной отчёт для аналитики
    from app.models.daily_report import DailyProductionReport
    import json
    
    daily_report = db.query(DailyProductionReport).filter(
        DailyProductionReport.date == production.date
    ).first()
    
    if not daily_report:
        daily_report = DailyProductionReport(date=production.date)
        db.add(daily_report)
    
    # Пересчитываем данные за весь день
    # Получаем все production runs за эту дату
    day_runs = db.query(ProductionRunModel).filter(
        ProductionRunModel.date == production.date
    ).all()
    
    total_output = 0
    stage_1_total = 0
    stage_2_total = 0
    products_summary = {}
    
    for run in day_runs:
        for output in run.outputs:
            total_output += output.total_kg
            
            if run.stage == 1:
                stage_1_total += output.total_kg
            else:
                stage_2_total += output.total_kg
            
            # Собираем данные по продуктам
            if output.product_id not in products_summary:
                products_summary[output.product_id] = {
                    "product_id": output.product_id,
                    "product_name": output.product.name,
                    "total_kg": 0,
                    "stage_1_kg": 0,
                    "stage_2_kg": 0
                }
            
            products_summary[output.product_id]["total_kg"] += output.total_kg
            if run.stage == 1:
                products_summary[output.product_id]["stage_1_kg"] += output.total_kg
            else:
                products_summary[output.product_id]["stage_2_kg"] += output.total_kg
    
    daily_report.total_output_kg = total_output
    daily_report.stage_1_total_kg = stage_1_total
    daily_report.stage_2_total_kg = stage_2_total
    daily_report.products_data = list(products_summary.values())
    
    db.commit()
    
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
    
    # Считаем проценты от общего производства
    total_output_kg = sum(p["kg"] for p in products_dict.values())
    
    # Добавляем автоматические 3% потерь для корректного расчета процентов
    # Если произведено X кг, то входное сырье = X / 0.97 (т.к. 3% потеря)
    EXPECTED_LOSS_PERCENT = 3.0
    expected_total_input = total_output_kg / (1 - EXPECTED_LOSS_PERCENT / 100)
    expected_loss_kg = expected_total_input - total_output_kg
    
    # Рассчитываем проценты для общего списка от входного сырья
    products_list = []
    for product_data in products_dict.values():
        product_data["percent"] = (product_data["kg"] / expected_total_input * 100) if expected_total_input > 0 else 0
        products_list.append(product_data)
    
    # Добавляем автоматическую потерю (расчетную ~3%)
    products_list.append({
        "product_name": "Потери (расчетные)",
        "kg": expected_loss_kg,
        "percent": EXPECTED_LOSS_PERCENT
    })
    
    # Рассчитываем проценты для этапа 1 от входного сырья этапа 1
    stage_1_total = sum(p["kg"] for p in stage_1_dict.values())
    expected_stage_1_input = stage_1_total / (1 - EXPECTED_LOSS_PERCENT / 100)
    expected_stage_1_loss = expected_stage_1_input - stage_1_total
    
    stage_1_list = []
    for product_data in stage_1_dict.values():
        product_data["percent"] = (product_data["kg"] / expected_stage_1_input * 100) if expected_stage_1_input > 0 else 0
        stage_1_list.append(product_data)
    
    # Добавляем потери для этапа 1
    if stage_1_total > 0:
        stage_1_list.append({
            "product_name": "Потери (расчетные)",
            "kg": expected_stage_1_loss,
            "percent": EXPECTED_LOSS_PERCENT
        })
    
    # Рассчитываем проценты для этапа 2 от входного сырья этапа 2
    stage_2_total = sum(p["kg"] for p in stage_2_dict.values())
    expected_stage_2_input = stage_2_total / (1 - EXPECTED_LOSS_PERCENT / 100)
    expected_stage_2_loss = expected_stage_2_input - stage_2_total
    
    stage_2_list = []
    for product_data in stage_2_dict.values():
        product_data["percent"] = (product_data["kg"] / expected_stage_2_input * 100) if expected_stage_2_input > 0 else 0
        stage_2_list.append(product_data)
    
    # Добавляем потери для этапа 2
    if stage_2_total > 0:
        stage_2_list.append({
            "product_name": "Потери (расчетные)",
            "kg": expected_stage_2_loss,
            "percent": EXPECTED_LOSS_PERCENT
        })
    
    return DailyReport(
        date=report_date,
        total_output_kg=total_output_kg,
        products=products_list,
        stage_1_products=stage_1_list,
        stage_2_products=stage_2_list
    )


@router.get("/analytics/daily", response_model=List[DailyReport])
def get_analytics_history(
    start_date: date = None,
    end_date: date = None,
    db: Session = Depends(get_db)
):
    """Получить историю дневных отчётов для аналитики"""
    from app.models.daily_report import DailyProductionReport
    
    query = db.query(DailyProductionReport)
    
    if start_date:
        query = query.filter(DailyProductionReport.date >= start_date)
    if end_date:
        query = query.filter(DailyProductionReport.date <= end_date)
    
    reports = query.order_by(DailyProductionReport.date.desc()).all()
    
    # Преобразуем в DailyReport схему
    result = []
    for report in reports:
        # Разбиваем products_data на stage 1 и stage 2
        stage_1_products = []
        stage_2_products = []
        all_products = []
        
        if report.products_data:
            for product in report.products_data:
                # Для общего списка
                all_products.append({
                    "product_name": product["product_name"],
                    "kg": product["total_kg"],
                    "percent": (product["total_kg"] / report.total_output_kg * 100) if report.total_output_kg > 0 else 0
                })
                
                # Для stage 1
                if product.get("stage_1_kg", 0) > 0:
                    stage_1_products.append({
                        "product_name": product["product_name"],
                        "kg": product["stage_1_kg"],
                        "percent": (product["stage_1_kg"] / report.stage_1_total_kg * 100) if report.stage_1_total_kg > 0 else 0
                    })
                
                # Для stage 2
                if product.get("stage_2_kg", 0) > 0:
                    stage_2_products.append({
                        "product_name": product["product_name"],
                        "kg": product["stage_2_kg"],
                        "percent": (product["stage_2_kg"] / report.stage_2_total_kg * 100) if report.stage_2_total_kg > 0 else 0
                    })
        
        result.append(DailyReport(
            date=report.date,
            total_output_kg=report.total_output_kg,
            products=all_products,
            stage_1_products=stage_1_products,
            stage_2_products=stage_2_products
        ))
    
    return result


@router.get("/analytics/financial", response_model=FinancialSummary)
def get_financial_summary(
    start_date: date = None,
    end_date: date = None,
    db: Session = Depends(get_db)
):
    """Получить агрегированные финансовые показатели за период"""
    from app.models.batch import Batch
    
    query = db.query(Batch).filter(Batch.status == "closed")
    
    if start_date:
        query = query.filter(Batch.closed_at >= start_date)
    if end_date:
        query = query.filter(Batch.closed_at <= end_date)
    
    batches = query.all()
    
    if not batches:
        return FinancialSummary(
            total_revenue=0,
            total_cost=0,
            total_profit=0,
            avg_profitability=0,
            total_output_kg=0,
            total_input_kg=0,
            total_loss_kg=0,
            loss_percent=0
        )
    
    # Агрегируем данные
    total_revenue = sum(b.total_revenue or 0 for b in batches)
    total_cost = sum(b.total_cost or 0 for b in batches)
    total_profit = sum(b.profit or 0 for b in batches)
    total_input_kg = sum(b.quantity_kg for b in batches)
    
    # Суммируем произведенную продукцию
    total_output_kg = 0
    for batch in batches:
        production_runs = db.query(ProductionRunModel).filter(
            ProductionRunModel.batch_id == batch.id,
            ProductionRunModel.stage == 1
        ).all()
        for run in production_runs:
            for output in run.outputs:
                total_output_kg += output.total_kg
    
    total_loss_kg = total_input_kg - total_output_kg
    loss_percent = (total_loss_kg / total_input_kg * 100) if total_input_kg > 0 else 0
    avg_profitability = (total_profit / total_cost * 100) if total_cost > 0 else 0
    
    return FinancialSummary(
        total_revenue=total_revenue,
        total_cost=total_cost,
        total_profit=total_profit,
        avg_profitability=avg_profitability,
        total_output_kg=total_output_kg,
        total_input_kg=total_input_kg,
        total_loss_kg=total_loss_kg,
        loss_percent=loss_percent
    )

@router.get("/stock/{product_id}")
def get_product_stock(product_id: int, db: Session = Depends(get_db)):
    """Получить доступное количество продукта на складе 2"""
    warehouse_2 = db.query(Warehouse).filter(Warehouse.name == "Склад 2").first()
    
    if not warehouse_2:
        return {"available_kg": 0}
    
    available_qty = db.query(func.sum(StockLot.quantity_kg)).filter(
        StockLot.product_id == product_id,
        StockLot.warehouse_id == warehouse_2.id,
        StockLot.quantity_kg > 0
    ).scalar() or 0
    
    return {"available_kg": available_qty}
