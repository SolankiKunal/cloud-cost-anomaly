CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cloud_costs (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL,
    service VARCHAR(100) NOT NULL,
    region VARCHAR(100) NOT NULL,
    usage DOUBLE PRECISION NOT NULL,
    cost DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL,
    predicted_cost DOUBLE PRECISION NOT NULL,
    actual_cost DOUBLE PRECISION,
    prediction_error DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS anomalies (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL,
    service VARCHAR(100) NOT NULL,
    actual_cost DOUBLE PRECISION NOT NULL,
    expected_cost DOUBLE PRECISION NOT NULL,
    anomaly_score DOUBLE PRECISION NOT NULL,
    severity VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'open'
);

CREATE TABLE IF NOT EXISTS model_runs (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    version VARCHAR(50) NOT NULL,
    training_date DATE NOT NULL,
    metrics JSONB
);

CREATE INDEX IF NOT EXISTS idx_cloud_costs_timestamp
ON cloud_costs(timestamp);

CREATE INDEX IF NOT EXISTS idx_cloud_costs_service
ON cloud_costs(service);

CREATE INDEX IF NOT EXISTS idx_anomalies_timestamp
ON anomalies(timestamp);

CREATE INDEX IF NOT EXISTS idx_anomalies_service
ON anomalies(service);