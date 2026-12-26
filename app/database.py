"""Подключение к базе данных PostgreSQL через SQLAlchemy.

Здесь создаются:
- engine          — низкоуровневое подключение к БД;
- SessionLocal    — фабрика сессий (единица работы с БД);
- Base            — базовый класс для ORM-моделей;
- get_db()        — зависимость FastAPI, выдающая сессию на время запроса.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from sqlalchemy.engine import URL

from app.vault import database_config

config = database_config()
url = URL.create("postgresql+psycopg2", username=config["user"], password=config["password"],
                 host=config["host"], port=config["port"], database=config["dbname"])
engine = create_engine(url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()


def get_db():
    """Зависимость FastAPI: открывает сессию и гарантированно закрывает её после запроса."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
