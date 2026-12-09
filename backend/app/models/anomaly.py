from datetime import datetime

from sqlalchemy import String, Float, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Anomaly(Base):
    __tablename__ = "anomalies"

    id: Mapped[int] = mapped_column(primary_key=True)

    timestamp: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    service: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    actual_cost: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    expected_cost: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    anomaly_score: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    severity: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="open"
    )