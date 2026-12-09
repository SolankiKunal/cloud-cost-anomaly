from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.cloud_cost import CloudCost
from app.schemas.cost import (
    CostResponse,
    CostSummary,
    ServiceCostSummary,
)

router = APIRouter(
    prefix="/costs",
    tags=["Costs"]
)


@router.get("", response_model=list[CostResponse])
def get_costs(
    service: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    query = db.query(CloudCost)

    if service:
        query = query.filter(
            CloudCost.service == service
        )

    return (
        query
        .order_by(CloudCost.timestamp.desc())
        .limit(limit)
        .all()
    )


@router.get("/summary", response_model=CostSummary)
def get_cost_summary(
    db: Session = Depends(get_db),
):
    result = db.query(
        func.coalesce(func.sum(CloudCost.cost), 0),
        func.coalesce(func.avg(CloudCost.cost), 0),
        func.count(CloudCost.id),
    ).one()

    return CostSummary(
        total_cost=float(result[0]),
        average_cost=float(result[1]),
        record_count=int(result[2]),
    )


@router.get(
    "/by-service",
    response_model=list[ServiceCostSummary]
)
def get_costs_by_service(
    db: Session = Depends(get_db),
):
    results = (
        db.query(
            CloudCost.service,
            func.sum(CloudCost.cost).label("total_cost"),
            func.avg(CloudCost.cost).label("average_cost"),
            func.count(CloudCost.id).label("record_count"),
        )
        .group_by(CloudCost.service)
        .order_by(
            func.sum(CloudCost.cost).desc()
        )
        .all()
    )

    return [
        ServiceCostSummary(
            service=row.service,
            total_cost=float(row.total_cost),
            average_cost=float(row.average_cost),
            record_count=int(row.record_count),
        )
        for row in results
    ]


@router.get("/daily-trend")
def get_daily_cost_trend(
    days: int = Query(default=60, ge=7, le=365),
    db: Session = Depends(get_db),
):
    # Query daily aggregates
    subquery = (
        db.query(
            func.date(CloudCost.timestamp).label("date"),
            CloudCost.service,
            func.sum(CloudCost.cost).label("cost")
        )
        .group_by(func.date(CloudCost.timestamp), CloudCost.service)
        .order_by(func.date(CloudCost.timestamp).desc())
    ).subquery()

    # Get distinct dates within the window
    dates_query = (
        db.query(func.date(CloudCost.timestamp).label("d"))
        .group_by(func.date(CloudCost.timestamp))
        .order_by(func.date(CloudCost.timestamp).desc())
        .limit(days)
        .all()
    )
    date_list = sorted([str(row.d) for row in dates_query])

    if not date_list:
        return []

    # Get all service rows in that date range
    records = (
        db.query(
            func.date(CloudCost.timestamp).label("date"),
            CloudCost.service,
            func.sum(CloudCost.cost).label("cost")
        )
        .filter(func.date(CloudCost.timestamp).in_(date_list))
        .group_by(func.date(CloudCost.timestamp), CloudCost.service)
        .all()
    )

    day_map = {d: {"date": d, "total": 0.0} for d in date_list}
    for r in records:
        d_str = str(r.date)
        c = round(float(r.cost), 2)
        day_map[d_str][r.service] = c
        day_map[d_str]["total"] = round(day_map[d_str]["total"] + c, 2)

    return [day_map[d] for d in date_list]