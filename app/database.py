"""Подключение к базе данных PostgreSQL через SQLAlchemy.

Здесь создаются:
- engine          — низкоуровневое подключение к БД;
- SessionLocal    — фабрика сессий (единица работы с БД);
- Base            — базовый класс для ORM-моделей;
- get_db()        — зависимость FastAPI, выдающая сессию на время запроса.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Строка подключения к PostgreSQL.
# Формат: postgresql://<пользователь>:<пароль>@<хост>:<порт>/<база>
DATABASE_URL = "postgresql://app_user:1@localhost:5432/defect_detection"

# pool_pre_ping=True — перед выдачей соединения из пула проверяем, что оно живо.
engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)

# Фабрика сессий: autocommit/autoflush выключаем, чтобы транзакциями управлять явно.
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)

# Базовый класс для всех ORM-моделей (нужен и модели, и Alembic'у).
Base = declarative_base()


def get_db():
    """Зависимость FastAPI: открывает сессию и гарантированно закрывает её после запроса."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
