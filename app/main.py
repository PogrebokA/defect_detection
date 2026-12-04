"""FastAPI-приложение учёта дефектов стальных изделий.

Эндпоинты:
    GET  /              — проверка работоспособности сервиса;
    POST /defects/      — сохранить результат обнаружения дефекта;
    GET  /defects/      — получить список записей;
    GET  /defects/{id}  — получить одну запись по идентификатору.

После сохранения новой записи приложение отправляет в PostgreSQL
уведомление (NOTIFY) по каналу defect_detected с payload "<id>,<defect_class>".
Отдельное приложение listener.py это уведомление принимает (LISTEN).
"""

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DefectDetection
from app.schemas import DefectCreate, DefectResponse

# Канал PostgreSQL для асинхронных уведомлений
NOTIFY_CHANNEL = "defect_detected"

app = FastAPI(
    title="Defect Detection API",
    description="Учебный сервис учёта дефектов стальных изделий (ВКР)",
    version="1.0.0",
)


@app.get("/", tags=["service"])
def root() -> dict:
    """Корневой эндпоинт: простая проверка, что сервис запущен."""
    return {
        "service": "Defect Detection API",
        "status": "ok",
        "docs": "/docs",
    }


@app.post("/defects/", response_model=DefectResponse, status_code=201, tags=["defects"])
def create_defect(payload: DefectCreate, db: Session = Depends(get_db)) -> DefectDetection:
    """Сохранить результат обнаружения дефекта и разослать уведомление.

    Уведомление отправляется в той же транзакции, что и INSERT:
    PostgreSQL доставит его слушателям только после успешного COMMIT.
    """
    # 1. Создаём ORM-объект из валидированных входных данных
    defect = DefectDetection(**payload.model_dump())
    db.add(defect)

    # 2. flush() выполняет INSERT и заполняет defect.id, но транзакцию не завершает
    db.flush()

    # 3. Формируем payload и отправляем NOTIFY через pg_notify (поддерживает параметры)
    notify_payload = f"{defect.id},{defect.defect_class}"
    db.execute(
        text("SELECT pg_notify(:channel, :payload)"),
        {"channel": NOTIFY_CHANNEL, "payload": notify_payload},
    )

    # 4. Фиксируем транзакцию: запись сохраняется, уведомление доставляется
    db.commit()
    db.refresh(defect)

    return defect


@app.get("/defects/", response_model=list[DefectResponse], tags=["defects"])
def list_defects(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Сколько записей пропустить"),
    limit: int = Query(100, ge=1, le=1000, description="Сколько записей вернуть"),
    defect_class: str | None = Query(None, description="Фильтр по классу дефекта"),
) -> list[DefectDetection]:
    """Вернуть список записей о дефектах (свежие — первыми)."""
    stmt = select(DefectDetection).order_by(DefectDetection.detected_at.desc())
    if defect_class:
        stmt = stmt.where(DefectDetection.defect_class == defect_class)
    stmt = stmt.offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


@app.get("/defects/{defect_id}", response_model=DefectResponse, tags=["defects"])
def get_defect(defect_id: int, db: Session = Depends(get_db)) -> DefectDetection:
    """Вернуть одну запись по id или 404, если её нет."""
    defect = db.get(DefectDetection, defect_id)
    if defect is None:
        raise HTTPException(status_code=404, detail="Defect not found")
    return defect


@app.get("/stats/", tags=["defects"])
def stats(db: Session = Depends(get_db)) -> dict:
    """Небольшая сводка: всего записей и распределение по классам дефектов."""
    total = db.scalar(select(func.count()).select_from(DefectDetection)) or 0
    by_class = db.execute(
        select(DefectDetection.defect_class, func.count())
        .group_by(DefectDetection.defect_class)
        .order_by(func.count().desc())
    ).all()
    return {
        "total": total,
        "by_class": [{"defect_class": name, "count": count} for name, count in by_class],
    }
