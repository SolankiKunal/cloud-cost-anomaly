from datetime import datetime

from sqlalchemy import Float, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(primary_key=True)

    timestamp: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    predicted_cost: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    actual_cost: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    prediction_error: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )