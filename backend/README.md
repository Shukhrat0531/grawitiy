# Backend README

## Установка

1. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # На Mac/Linux
# или
venv\Scripts\activate  # На Windows
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Создайте файл `.env` на основе `.env.example`:
```bash
cp .env.example .env
```

4. Настройте PostgreSQL базу данных и обновите `DATABASE_URL` в `.env`

5. Запустите сервер:
```bash
uvicorn app.main:app --reload
```

API будет доступен на `http://localhost:8000`
Документация: `http://localhost:8000/docs`
