from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.anomaly import Anomaly
from app.schemas.anomaly import AnomalyResponse

router = APIRouter(
    prefix="/anomalies",
    tags=["Anomalies"]
)


@router.get("", response_model=list[AnomalyResponse])
def get_anomalies(
    service: str | None = Query(default=None),
    status: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    query = db.query(Anomaly)

    if service:
        query = query.filter(
            Anomaly.service == service
        )

    if status:
        query = query.filter(
            Anomaly.status == status
        )

    if severity:
        query = query.filter(
            Anomaly.severity.ilike(severity)
        )


    return (
        query
        .order_by(Anomaly.timestamp.desc())
        .limit(limit)
        .all()
    )


@router.get(
    "/{anomaly_id}",
    response_model=AnomalyResponse
)
def get_anomaly(
    anomaly_id: int,
    db: Session = Depends(get_db),
):
    anomaly = (
        db.query(Anomaly)
        .filter(Anomaly.id == anomaly_id)
        .first()
    )

    if anomaly is None:
        raise HTTPException(
            status_code=404,
            detail="Anomaly not found"
        )

    return anomaly