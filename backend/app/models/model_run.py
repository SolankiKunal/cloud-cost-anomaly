from datetime import date

from sqlalchemy import String, Date, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ModelRun(Base):
    __tablename__ = "model_runs"

    id: Mapped[int] = mapped_column(primary_key=True)

    model_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    version: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    training_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    metrics: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )