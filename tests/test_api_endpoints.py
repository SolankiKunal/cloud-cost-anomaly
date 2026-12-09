def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "version" in response.json()


def test_costs_endpoints(client):
    # /costs
    res = client.get("/costs?limit=10")
    assert res.status_code == 200
    items = res.json()
    assert isinstance(items, list)
    assert len(items) <= 10

    # /costs/summary
    res_sum = client.get("/costs/summary")
    assert res_sum.status_code == 200
    data = res_sum.json()
    assert "total_cost" in data
    assert "record_count" in data
    assert data["record_count"] > 0

    # /costs/by-service
    res_serv = client.get("/costs/by-service")
    assert res_serv.status_code == 200
    assert len(res_serv.json()) == 6

    # /costs/daily-trend
    res_trend = client.get("/costs/daily-trend?days=14")
    assert res_trend.status_code == 200
    assert isinstance(res_trend.json(), list)


def test_dashboard_summary(client):
    res = client.get("/dashboard/summary")
    assert res.status_code == 200
    data = res.json()
    assert "total_cost" in data
    assert "total_records" in data
    assert "total_anomalies" in data
    assert "average_daily_cost" in data
    assert "recent_anomalies" in data


def test_anomalies_endpoints(client):
    res = client.get("/anomalies")
    assert res.status_code == 200
    anomalies = res.json()
    assert isinstance(anomalies, list)
    assert len(anomalies) > 0

    first_id = anomalies[0]["id"]
    res_single = client.get(f"/anomalies/{first_id}")
    assert res_single.status_code == 200
    assert res_single.json()["id"] == first_id

    # Filter test
    res_filtered = client.get("/anomalies?service=EC2")
    assert res_filtered.status_code == 200
    for a in res_filtered.json():
        assert a["service"] == "EC2"


def test_forecast_endpoint(client):
    res = client.get("/forecast?horizon=7")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "available"
    assert "model_used" in data
    assert "metrics" in data
    assert "future_projections" in data
    assert len(data["future_projections"]) == 7


def test_predict_endpoint(client):
    payload = {
        "hour": 14,
        "day": 20,
        "day_of_week": 3,
        "week": 12,
        "month": 3,
        "is_weekend": 0,
        "rolling_mean_7": 200.0,
        "rolling_mean_14": 195.0,
        "rolling_std_7": 15.0,
        "previous_day_cost": 205.0,
        "previous_week_cost": 198.0,
        "cost_growth_rate": 0.02,
        "usage_hours": 24.0,
        "data_transfer_gb": 20.0,
        "storage_gb": 200.0,
        "request_count": 12000,
        "cpu_utilization": 40.0,
        "memory_utilization": 50.0,
        "service": "EC2",
        "region": "us-east-1",
        "environment": "production",
        "instance_type": "m5.large",
    }
    res = client.post("/predict", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "predicted_cost" in data
    assert data["predicted_cost"] > 0


def test_detect_anomaly_endpoint(client):
    payload = {
        "timestamp": "2025-06-01T00:00:00",
        "service": "EC2",
        "daily_cost": 850.0,
        "rolling_mean_7": 150.0,
        "rolling_mean_14": 145.0,
        "rolling_std_7": 12.0,
        "previous_day_cost": 155.0,
        "previous_week_cost": 148.0,
        "usage_hours": 24.0,
        "data_transfer_gb": 50.0,
        "storage_gb": 300.0,
        "request_count": 30000,
        "cpu_utilization": 95.0,
        "memory_utilization": 98.0,
    }
    res = client.post("/detect-anomaly", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "is_anomaly" in data
    assert "anomaly_score" in data


def test_root_cause_endpoints(client):
    res_sum = client.get("/root-cause/summary")
    assert res_sum.status_code == 200
    assert "items" in res_sum.json()

    res_fac = client.get("/root-cause/factors")
    assert res_fac.status_code == 200
    assert "items" in res_fac.json()

    res_det = client.get("/root-cause/details")
    assert res_det.status_code == 200
    assert "items" in res_det.json()


def test_model_performance_endpoints(client):
    res_f = client.get("/model-performance/forecasting")
    assert res_f.status_code == 200
    assert "items" in res_f.json()

    res_a = client.get("/model-performance/anomalies")
    assert res_a.status_code == 200
    data = res_a.json()
    assert "models" in data
    assert "confusion_matrix" in data

    res_m = client.get("/model-performance/metadata")
    assert res_m.status_code == 200
    assert "forecasting_model" in res_m.json()
