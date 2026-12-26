"""ORM-модели (таблицы) базы данных."""

from sqlalchemy import Column, DateTime, Float, Integer, String, Text, func

from app.database import Base


class DefectDetection(Base):
    """Запись о найденном дефекте стального изделия.

    Одна строка = один результат работы ML-модели по одному изображению.
    """

    __tablename__ = "defect_detections"

    # Первичный ключ
    id = Column(Integer, primary_key=True)

    # Имя файла изображения, на котором найден дефект
    image_filename = Column(String(255), nullable=False)

    # Класс дефекта (например, scratches, crack, porosity)
    defect_class = Column(String(100), nullable=False, index=True)

    # Уверенность модели в диапазоне 0..1
    confidence = Column(Float, nullable=False)

    # Координаты и размеры ограничивающей рамки (могут отсутствовать)
    bbox_x = Column(Float, nullable=True)
    bbox_y = Column(Float, nullable=True)
    bbox_w = Column(Float, nullable=True)
    bbox_h = Column(Float, nullable=True)

    # Произвольный комментарий оператора
    comment = Column(Text, nullable=True)

    status = Column(String(16), nullable=False, server_default="new")

    # Дата и время обнаружения: по умолчанию — текущее время на сервере БД
    detected_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    def __repr__(self) -> str:
        """Удобное текстовое представление объекта для логов и отладки."""
        return (
            f"<DefectDetection id={self.id} class={self.defect_class!r} "
            f"confidence={self.confidence} file={self.image_filename!r}>"
        )
