from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.database import engine, Base
from .api.routes import products, batches, production, settings, services, other_expenses

# Импортируем все модели для создания таблиц
from .models.product import Product
from .models.batch import Batch
from .models.production import ProductionRun, ProductionOutput
from .models.warehouse import Warehouse, StockLot
from .models.sale import Sale
from .models.expense import Expense
from .models.user import User
from .models.daily_report import DailyProductionReport
from .models.settings import ProductionSettings
from .models.service import Service
from .models.other_expense import OtherExpense

# Создаём все таблицы
Base.metadata.create_all(bind=engine)

app = FastAPI(title="MillERP API", version="1.0.0")

# CORS настройки
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роуты
app.include_router(products.router, prefix="/api")
app.include_router(batches.router, prefix="/api")
app.include_router(production.router, prefix="/api")
app.include_router(settings.router, prefix="/api")
app.include_router(services.router, prefix="/api")
app.include_router(other_expenses.router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "MillERP API is running"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
