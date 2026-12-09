from datetime import datetime

from sqlalchemy import String, Float, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class CloudCost(Base):
    __tablename__ = "cloud_costs"

    id: Mapped[int] = mapped_column(primary_key=True)

    timestamp: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    service: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    region: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    usage: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    cost: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )