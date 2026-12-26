"""Pydantic-схемы: валидация входных данных и формат ответов API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DefectCreate(BaseModel):
    """Схема входных данных при создании записи о дефекте (POST /defects/)."""

    image_filename: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Имя файла изображения",
        examples=["steel_001.jpg"],
    )
    defect_class: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Класс дефекта",
        examples=["scratches"],
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Уверенность модели от 0 до 1",
    )

    # Координаты рамки — необязательные
    bbox_x: float | None = Field(default=None, description="X верхнего левого угла рамки")
    bbox_y: float | None = Field(default=None, description="Y верхнего левого угла рамки")
    bbox_w: float | None = Field(default=None, description="Ширина рамки")
    bbox_h: float | None = Field(default=None, description="Высота рамки")

    comment: str | None = Field(default=None, description="Комментарий оператора")


class DefectResponse(BaseModel):
    """Схема ответа API: запись о дефекте целиком, включая id и время."""

    # from_attributes=True позволяет собирать схему прямо из ORM-объекта
    model_config = ConfigDict(from_attributes=True)

    id: int
    image_filename: str
    defect_class: str
    confidence: float
    bbox_x: float | None = None
    bbox_y: float | None = None
    bbox_w: float | None = None
    bbox_h: float | None = None
    comment: str | None = None
    detected_at: datetime
    status: str
