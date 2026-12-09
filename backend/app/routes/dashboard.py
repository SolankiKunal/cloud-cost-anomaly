from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.anomaly import Anomaly
from app.models.cloud_cost import CloudCost

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/summary")
def dashboard_summary(
    db: Session = Depends(get_db),
):
    total_cost = (
        db.query(
            func.coalesce(
                func.sum(CloudCost.cost),
                0.0
            )
        )
        .scalar()
    )

    total_records = (
        db.query(func.count(CloudCost.id))
        .scalar()
    )

    total_anomalies = (
        db.query(func.count(Anomaly.id))
        .scalar()
    )

    open_anomalies = (
        db.query(func.count(Anomaly.id))
        .filter(
            Anomaly.status == "open"
        )
        .scalar()
    )

    distinct_days = (
        db.query(func.count(func.distinct(func.date(CloudCost.timestamp))))
        .scalar()
    ) or 1

    total_cost_val = float(total_cost or 0.0)
    total_rec_val = int(total_records or 0)
    total_anom_val = int(total_anomalies or 0)
    open_anom_val = int(open_anomalies or 0)

    average_daily_cost = round(total_cost_val / max(distinct_days, 1), 2)
    anomaly_percentage = round((total_anom_val / max(total_rec_val, 1)) * 100, 2)

    recent_anomalies = (
        db.query(Anomaly)
        .order_by(Anomaly.timestamp.desc())
        .limit(5)
        .all()
    )

    return {
        "total_cost": round(total_cost_val, 2),
        "average_daily_cost": average_daily_cost,
        "total_records": total_rec_val,
        "total_anomalies": total_anom_val,
        "open_anomalies": open_anom_val,
        "anomaly_percentage": anomaly_percentage,
        "recent_anomalies": [
            {
                "id": a.id,
                "timestamp": a.timestamp.isoformat(),
                "service": a.service,
                "actual_cost": a.actual_cost,
                "expected_cost": a.expected_cost,
                "anomaly_score": round(a.anomaly_score, 2),
                "severity": a.severity,
                "status": a.status,
            }
            for a in recent_anomalies
        ],
    }