from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime
from typing import List, Optional
from app.core.database import get_db
from app.models.other_expense import OtherExpense as OtherExpenseModel
from app.schemas.other_expense import OtherExpense, OtherExpenseCreate, OtherExpenseUpdate, OtherExpenseSummary


router = APIRouter(prefix="/other-expenses", tags=["other-expenses"])


@router.get("/", response_model=List[OtherExpense])
def get_other_expenses(
    skip: int = 0,
    limit: int = 100,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """Получить список всех прочих расходов"""
    query = db.query(OtherExpenseModel)
    
    if start_date:
        query = query.filter(OtherExpenseModel.date >= start_date)
    if end_date:
        query = query.filter(OtherExpenseModel.date <= end_date)
    
    expenses = query.order_by(OtherExpenseModel.date.desc()).offset(skip).limit(limit).all()
    return expenses


@router.get("/summary", response_model=OtherExpenseSummary)
def get_other_expenses_summary(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """Получить сводку по прочим расходам за период"""
    query = db.query(OtherExpenseModel)
    
    if start_date:
        query = query.filter(OtherExpenseModel.date >= start_date)
    if end_date:
        query = query.filter(OtherExpenseModel.date <= end_date)
    
    expenses = query.all()
    total_amount = sum(e.amount for e in expenses)
    
    return OtherExpenseSummary(
        total_amount=total_amount,
        count=len(expenses)
    )


@router.get("/{expense_id}", response_model=OtherExpense)
def get_other_expense(expense_id: int, db: Session = Depends(get_db)):
    """Получить детали расхода"""
    expense = db.query(OtherExpenseModel).filter(OtherExpenseModel.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.post("/", response_model=OtherExpense, status_code=201)
def create_other_expense(expense: OtherExpenseCreate, db: Session = Depends(get_db)):
    """Создать новый расход"""
    db_expense = OtherExpenseModel(**expense.dict())
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense


@router.patch("/{expense_id}", response_model=OtherExpense)
def update_other_expense(expense_id: int, expense_update: OtherExpenseUpdate, db: Session = Depends(get_db)):
    """Обновить расход"""
    expense = db.query(OtherExpenseModel).filter(OtherExpenseModel.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    update_data = expense_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(expense, field, value)
    
    db.commit()
    db.refresh(expense)
    return expense


@router.delete("/{expense_id}", status_code=204)
def delete_other_expense(expense_id: int, db: Session = Depends(get_db)):
    """Удалить расход"""
    expense = db.query(OtherExpenseModel).filter(OtherExpenseModel.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    db.delete(expense)
    db.commit()
    
    return None
