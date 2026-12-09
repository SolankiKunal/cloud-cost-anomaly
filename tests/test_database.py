from app.database import engine, SessionLocal
from app.models.cloud_cost import CloudCost
from app.models.anomaly import Anomaly
from sqlalchemy import text


def test_database_connection():
    with engine.connect() as conn:
        res = conn.execute(text("SELECT 1")).scalar()
        assert res == 1


def test_cloud_costs_table_populated():
    db = SessionLocal()
    try:
        count = db.query(CloudCost).count()
        assert count > 0, "cloud_costs table should have ingested rows"
        sample = db.query(CloudCost).first()
        assert sample.service in {"EC2", "S3", "RDS", "Lambda", "EBS", "CloudFront"}
        assert sample.cost >= 0
    finally:
        db.close()


def test_anomalies_table_populated():
    db = SessionLocal()
    try:
        count = db.query(Anomaly).count()
        assert count > 0, "anomalies table should have ingested detected anomalies"
        sample = db.query(Anomaly).first()
        assert sample.severity in {"High", "Medium", "Low", "high", "medium", "low"}
    finally:
        db.close()
